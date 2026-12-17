import numpy as np, onnxruntime as ort, os
from PIL import Image

MODELS = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sources', 'models')
_S = {}


def sess(name):
    if name not in _S:
        o = ort.SessionOptions(); o.intra_op_num_threads = os.cpu_count()
        _S[name] = ort.InferenceSession(os.path.join(MODELS, name + '.onnx'), o, providers=['CPUExecutionProvider'])
    return _S[name]


def upscale(im, model='srvgg', tile=256, pad=12):
    """PIL RGB -> PIL RGB at 4x."""
    s = sess(model)
    a = np.asarray(im.convert('RGB'), np.float32).transpose(2, 0, 1)[None] / 255.0
    _, _, H, W = a.shape
    out = np.zeros((1, 3, H * 4, W * 4), np.float32)
    for y in range(0, H, tile):
        for x in range(0, W, tile):
            y0, x0 = max(y - pad, 0), max(x - pad, 0)
            y1, x1 = min(y + tile + pad, H), min(x + tile + pad, W)
            r = s.run(None, {'input': a[:, :, y0:y1, x0:x1]})[0]
            ty, tx = (y - y0) * 4, (x - x0) * 4
            hh, ww = (min(y + tile, H) - y) * 4, (min(x + tile, W) - x) * 4
            out[:, :, y * 4:y * 4 + hh, x * 4:x * 4 + ww] = r[:, :, ty:ty + hh, tx:tx + ww]
    out = (np.clip(out[0].transpose(1, 2, 0), 0, 1) * 255 + 0.5).astype(np.uint8)
    return Image.fromarray(out)
