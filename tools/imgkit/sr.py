"""Real-ESRGAN without torch: read the .pth weights, build an ONNX graph, run it on onnxruntime."""
import zipfile, pickle, numpy as np, onnx, sys, os
from onnx import helper, TensorProto, numpy_helper


class _Storage:
    def __init__(self, key, dtype): self.key, self.dtype = key, dtype


def load_pth(path):
    z = zipfile.ZipFile(path)
    root = z.namelist()[0].split('/')[0]
    DT = {'FloatStorage': np.float32, 'HalfStorage': np.float16}

    def rebuild(storage, offset, size, stride, *a):
        raw = np.frombuffer(z.read(f'{root}/data/{storage.key}'), dtype=storage.dtype)
        n = int(np.prod(size)) if size else 1
        arr = raw[offset:offset + n] if all(True for _ in [0]) else raw
        return np.lib.stride_tricks.as_strided(raw[offset:], shape=size, strides=[s * raw.itemsize for s in stride]).copy() if size else raw[offset:offset+1].copy()

    class U(pickle.Unpickler):
        def find_class(self, mod, name):
            if name == '_rebuild_tensor_v2': return rebuild
            if name == 'OrderedDict': import collections; return collections.OrderedDict
            if name.endswith('Storage'): return name
            if name == '_rebuild_parameter': return lambda d, *a: d
            return super().find_class(mod, name)

        def persistent_load(self, pid):
            _, typ, key, loc, n = pid
            return _Storage(key, DT.get(typ if isinstance(typ, str) else typ.__name__, np.float32))

    sd = U(z.open(f'{root}/data.pkl')).load()
    for k in ('params_ema', 'params'):
        if k in sd: sd = sd[k]; break
    return {k: v.astype(np.float32) for k, v in sd.items()}


class G:
    def __init__(self, w): self.w, self.nodes, self.inits, self.i = w, [], [], 0
    def n(self, p): self.i += 1; return f'{p}{self.i}'
    def const(self, arr, name=None):
        name = name or self.n('c'); self.inits.append(numpy_helper.from_array(np.asarray(arr), name)); return name
    def conv(self, x, key, act=None):
        W, B = self.const(self.w[key + '.weight']), self.const(self.w[key + '.bias'])
        k = self.w[key + '.weight'].shape[-1]
        y = self.n('conv'); self.nodes.append(helper.make_node('Conv', [x, W, B], [y], pads=[k // 2] * 4))
        if act == 'lrelu':
            z = self.n('lr'); self.nodes.append(helper.make_node('LeakyRelu', [y], [z], alpha=0.2)); return z
        if act == 'prelu':
            s = self.const(self.w[key.replace('body', 'body') + '_prelu'].reshape(-1, 1, 1)) if False else None
        return y
    def op(self, t, ins, **kw):
        y = self.n(t); self.nodes.append(helper.make_node(t, ins, [y], **kw)); return y


def srvgg(w):
    g = G(w); x = 'input'; h = x
    idx = sorted({int(k.split('.')[1]) for k in w if k.startswith('body.')})
    for i in idx:
        key = f'body.{i}'
        if key + '.weight' in w and w[key + '.weight'].ndim == 4:
            h = g.conv(h, key)
        else:  # PReLU
            h = g.op('PRelu', [h, g.const(w[key + '.weight'].reshape(-1, 1, 1))])
    h = g.op('DepthToSpace', [h], blocksize=4, mode='CRD')
    base = g.op('Resize', [x, '', g.const(np.array([1, 1, 4, 4], np.float32))], mode='nearest')
    out = helper.make_node('Add', [h, base], ['output']); g.nodes.append(out)
    return g


def rrdb(w):
    g = G(w); x = 'input'
    fea = g.conv(x, 'conv_first'); trunk = fea
    nb = len({k.split('.')[1] for k in w if k.startswith('body.')})
    for b in range(nb):
        rin = trunk
        for r in (1, 2, 3):
            p = f'body.{b}.rdb{r}'; xs = [rin]
            for c in range(1, 5):
                cat = xs[0] if len(xs) == 1 else g.op('Concat', xs, axis=1)
                xs.append(g.conv(cat, f'{p}.conv{c}', 'lrelu'))
            x5 = g.conv(g.op('Concat', xs, axis=1), f'{p}.conv5')
            rin = g.op('Add', [g.op('Mul', [x5, g.const(np.float32(0.2))]), rin])
        trunk = g.op('Add', [g.op('Mul', [rin, g.const(np.float32(0.2))]), trunk])
    fea = g.op('Add', [fea, g.conv(trunk, 'conv_body')])
    for u in ('conv_up1', 'conv_up2'):
        fea = g.op('Resize', [fea, '', g.const(np.array([1, 1, 2, 2], np.float32))], mode='nearest')
        fea = g.conv(fea, u, 'lrelu')
    fea = g.conv(g.conv(fea, 'conv_hr', 'lrelu'), 'conv_last')
    g.nodes.append(helper.make_node('Identity', [fea], ['output']))
    return g


def build(pth, out):
    w = load_pth(pth)
    g = srvgg(w) if 'conv_first.weight' not in w else rrdb(w)
    graph = helper.make_graph(g.nodes, 'sr', [helper.make_tensor_value_info('input', TensorProto.FLOAT, [1, 3, None, None])],
                              [helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 3, None, None])], g.inits)
    m = helper.make_model(graph, opset_imports=[helper.make_opsetid('', 17)]); m.ir_version = 8
    onnx.save(m, out); print('saved', out, len(g.nodes), 'nodes')


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
