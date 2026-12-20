"""Hindi text for the English/Hindi switch. Keys are the exact inner HTML of headings, menu links, buttons and short ledes.
build_pages.write() adds data-hi="…" to matching elements; assets/lang.js swaps them when Hindi is chosen."""
import re, html

G = '<span class="gold">'
HI = {
    # menu, header, footer
    'Paints': 'पेंट', 'Bath &amp; Sanitary': 'बाथ और सैनिटरी', 'Pipes &amp; Plumbing': 'पाइप और प्लंबिंग', 'Fix &amp; Waterproof': 'रिपेयर और वॉटरप्रूफ़',
    'Tools &amp; Hardware': 'टूल्स और हार्डवेयर', 'Colour Studio': 'कलर स्टूडियो', 'Ideas &amp; Guides': 'आइडिया और गाइड', 'Visit Us': 'दुकान पर आएँ',
    'Shop': 'खरीदें', 'Visit': 'पता', 'Contact': 'संपर्क', 'Your trusted hardware partner': 'आपका भरोसेमंद हार्डवेयर साथी',
    'Tell us your problem': 'अपनी समस्या बताएँ', 'Get directions': 'रास्ता देखें', 'WhatsApp us': 'WhatsApp करें',
    'Shalimar tinting machine in the shop': 'दुकान में शालीमार टिंटिंग मशीन',
    # home
    G + 'Finishes worthy</span>': G + 'आपके सपनों के घर</span>',
    'Everything for your home, ' + G + 'one address</span>': 'घर की हर ज़रूरत, ' + G + 'एक ही पते पर</span>',
    'What are you ' + G + 'working on?</span>': 'आप क्या ' + G + 'बना रहे हैं?</span>',
    'Luxury for your ' + G + 'walls</span>': 'आपकी दीवारों के लिए ' + G + 'बेहतरीन रंग</span>',
    'A glimpse of ' + G + 'the shop</span>': 'हमारी ' + G + 'दुकान की झलक</span>',
    'Brands we ' + G + 'proudly stock</span>': 'हमारे ' + G + 'भरोसेमंद ब्रांड</span>',
    'Seepage? A leaking tap? ' + G + 'Rust on the gate?</span>': 'सीलन? टपकता नल? ' + G + 'गेट पर जंग?</span>',
    'Request a ' + G + 'quote</span>': G + 'कोटेशन</span> माँगें',
    'Come see the ' + G + 'shop</span>': G + 'दुकान</span> पर आइए',
    'More than a ' + G + 'shop counter</span>': 'सिर्फ़ दुकान नहीं, ' + G + 'पूरी मदद</span>',
    'Explore the collection': 'पूरा कलेक्शन देखें', 'Speak to us': 'हमसे बात करें', 'Explore': 'देखें',
    'Living room': 'लिविंग रूम', 'Bedroom': 'बेडरूम', 'Outside walls': 'बाहरी दीवारें', 'Bathroom': 'बाथरूम', 'Kitchen': 'किचन', 'Leaks &amp; repairs': 'लीकेज और रिपेयर',
    'Shades tinted while you wait': 'आपके सामने शेड तैयार', 'Home &amp; site delivery': 'घर और साइट पर डिलीवरी',
    'Painter &amp; plumber referral': 'पेंटर और प्लंबर से संपर्क', 'Bulk &amp; project orders': 'बल्क और प्रोजेक्ट ऑर्डर',
    'Open in Google Maps': 'Google Maps में खोलें', 'Hours, map &amp; services': 'समय, नक्शा और सेवाएँ',
    # hub & categories
    G + 'The Collection</span>': G + 'हमारा कलेक्शन</span>', 'Our ' + G + 'favourites</span>': 'हमारी ' + G + 'पसंद</span>',
    'Tell us the ' + G + 'problem</span>': 'अपनी ' + G + 'समस्या बताएँ</span>', 'Tell us ' + G + 'the problem</span>': 'अपनी ' + G + 'समस्या बताएँ</span>',
    G + 'The Paint Atelier</span>': G + 'पेंट कलेक्शन</span>', G + 'The Bath Collection</span>': G + 'बाथ कलेक्शन</span>',
    G + 'The Builder’s Edit</span>': G + 'टूल्स और हार्डवेयर</span>', 'We stock ' + G + 'much more</span>': 'हमारे पास ' + G + 'और भी बहुत कुछ है</span>',
    'Tell us the ' + G + 'job</span>': 'अपना ' + G + 'काम बताएँ</span>',
    'Two questions. ' + G + 'Your perfect paint.</span>': 'दो सवाल, ' + G + 'आपका सही पेंट</span>',
    'How much will ' + G + 'you need?</span>': 'आपको ' + G + 'कितना लगेगा?</span>',
    'Any shade, ' + G + 'mixed while you wait</span>': 'कोई भी शेड, ' + G + 'आपके सामने तैयार</span>',
    'Shalimar shades, ' + G + 'tinted while you wait</span>': 'शालीमार शेड, ' + G + 'आपके सामने तैयार</span>',
    # pipes
    G + 'Pipes &amp; Plumbing</span>': G + 'पाइप और प्लंबिंग</span>', 'Which pipe ' + G + 'do I need?</span>': 'मुझे ' + G + 'कौन-सा पाइप चाहिए?</span>',
    'Send us your ' + G + 'pipe list</span>': 'अपनी ' + G + 'पाइप लिस्ट भेजें</span>',
    'Which pipe do I need?': 'कौन-सा पाइप चाहिए?', 'Send a pipe list': 'पाइप लिस्ट भेजें',
    'Hot &amp; cold water lines': 'गर्म और ठंडे पानी की लाइन', 'Cold water &amp; tank lines': 'ठंडा पानी और टंकी लाइन', 'Drainage &amp; SWR': 'ड्रेनेज और SWR',
    'Borewell &amp; submersible': 'बोरवेल और सबमर्सिबल', 'Farm &amp; garden': 'खेत और बगीचा', 'Water tanks': 'पानी की टंकी', 'Valves &amp; solvent cement': 'वाल्व और सॉल्वेंट सीमेंट',
    'Hot water': 'गर्म पानी', 'Cold water &amp; tank': 'ठंडा पानी और टंकी', 'Drainage': 'ड्रेनेज', 'Borewell': 'बोरवेल', 'Water tank': 'पानी की टंकी',
    'Ask for this': 'इसके बारे में पूछें', 'Send on WhatsApp': 'WhatsApp पर भेजें', 'Or call the shop': 'या दुकान पर कॉल करें',
    # fix & waterproof
    G + 'Fix &amp; Waterproof</span>': G + 'रिपेयर और वॉटरप्रूफ़</span>', 'What’s ' + G + 'the job?</span>': 'आपको ' + G + 'क्या ठीक करना है?</span>',
    'How much ' + G + 'waterproofing?</span>': 'कितना ' + G + 'वॉटरप्रूफ़िंग लगेगा?</span>',
    'What’s the job?': 'क्या ठीक करना है?', 'How much do I need?': 'कितना लगेगा?',
    'Stop roof &amp; terrace leakage': 'छत की लीकेज रोकें', 'Stop wall dampness &amp; seepage': 'दीवार की सीलन रोकें', 'Bathroom &amp; tank waterproofing': 'बाथरूम और टंकी वॉटरप्रूफ़िंग',
    'Fix pipe leaks': 'पाइप लीकेज ठीक करें', 'Wood &amp; laminate gluing': 'लकड़ी और लैमिनेट चिपकाना', 'Tile &amp; stone fixing': 'टाइल और पत्थर लगाना', 'Instant repairs': 'तुरंत रिपेयर',
    'Reviews': 'रिव्यू', 'Review us <span class="gold">on Google</span>': 'Google पर <span class="gold">रिव्यू दें</span>', 'Write a Google review': 'Google रिव्यू लिखें', 'Read our reviews': 'हमारे रिव्यू पढ़ें',
    'Bought from us? A quick Google review helps other families in Ujjain find a shop they can trust – it takes a minute.': 'हमसे सामान लिया? एक छोटा-सा Google रिव्यू उज्जैन के दूसरे परिवारों को भरोसेमंद दुकान ढूँढने में मदद करता है – बस एक मिनट लगता है।',
    'Concrete, plaster &amp; repair': 'कंक्रीट, प्लास्टर और रिपेयर', 'Coming soon': 'जल्द आ रहा है', 'New at Manoj Hardware': 'मनोज हार्डवेयर में नया', 'Tell me when it arrives': 'आने पर मुझे बताएं',
    'One of the best waterproofing and multipurpose waterproofing compounds – it helps improve your colour’s binding and shine, and much more. Arriving at our counter soon.': 'सबसे अच्छे वॉटरप्रूफ़िंग और मल्टीपर्पस वॉटरप्रूफ़िंग कंपाउंड में से एक – यह आपके रंग की पकड़ (बाइंडिंग) और चमक बढ़ाता है, और भी बहुत कुछ। जल्द ही हमारी दुकान पर।',
    'Home, school &amp; craft': 'घर, स्कूल और क्राफ़्ट',
    'Roof &amp; terrace leakage': 'छत की लीकेज', 'Wall dampness &amp; seepage': 'दीवार की सीलन', 'Pipe leaks': 'पाइप लीकेज',
    'A crack, joint or patch': 'दरार, जोड़ या छोटा हिस्सा', 'A whole roof, wall or room': 'पूरी छत, दीवार या कमरा', 'Ask about this job': 'इस काम के बारे में पूछें',
    # ideas & visit
    G + 'Ideas &amp; Guides</span>': G + 'आइडिया और गाइड</span>', 'Ask ' + G + 'the counter</span>': G + 'हमसे</span> पूछें',
    'How much paint do I need?': 'मुझे कितना पेंट चाहिए?', 'Interior or exterior paint?': 'अंदर का पेंट या बाहर का?', 'Matt, satin or gloss?': 'मैट, साटिन या ग्लॉस?',
    'Repainting checklist': 'दोबारा पेंट करने की चेकलिस्ट', 'How to stop dampness on walls': 'दीवार की सीलन कैसे रोकें',
    'Waterproof your terrace before the monsoon': 'बारिश से पहले छत वॉटरप्रूफ़ करें', 'Bathroom fitting checklist': 'बाथरूम फ़िटिंग चेकलिस्ट',
    'Kitchen refresh on a budget': 'कम बजट में नया किचन',
    G + 'Visit the shop</span>': G + 'दुकान पर आइए</span>', 'See ' + G + 'the store</span>': G + 'दुकान</span> देखें',
    'Send your ' + G + 'list first</span>': 'पहले अपनी ' + G + 'लिस्ट भेजें</span>', 'Send my list': 'मेरी लिस्ट भेजें',
    'Ask on WhatsApp': 'WhatsApp पर पूछें', 'Call the shop': 'दुकान पर कॉल करें', 'Send a photo': 'फ़ोटो भेजें',
    # colour studio
    G + 'Colour Studio</span>': G + 'कलर स्टूडियो</span>',
}
HI.update({
    G + 'Finishes worthy</span><em>of the home you dream of.</em>': G + 'आपके सपनों के घर</span><em>के लिए बेहतरीन फ़िनिश।</em>',
    'Signature paints, sculpted bath fittings and trusted building essentials – hand-picked from India’s finest brands, with honest advice at our counter.':
        'बेहतरीन पेंट, सुंदर बाथ फ़िटिंग और भरोसेमंद बिल्डिंग सामान – भारत के सबसे अच्छे ब्रांड से चुने हुए, और हमारे काउंटर पर ईमानदार सलाह।',
    'Paints, bath fittings, pipes, waterproofing and tools – shown beautifully, explained simply. Tap any product to see where it is used and enquire in one tap.':
        'पेंट, बाथ फ़िटिंग, पाइप, वॉटरप्रूफ़िंग और टूल्स – आसान भाषा में। किसी भी प्रोडक्ट पर टैप करें, देखें वह कहाँ काम आता है, और एक टैप में पूछें।',
    'Start with the room. We’ll show you the paints, fittings and fixes that suit it.': 'कमरा चुनें – हम उसके लिए सही पेंट, फ़िटिंग और रिपेयर सामान दिखाएँगे।',
    'Paints, bath fittings, pipes, waterproofing and tools from the brands we trust – shown beautifully, explained simply.':
        'भरोसेमंद ब्रांड के पेंट, बाथ फ़िटिंग, पाइप, वॉटरप्रूफ़िंग और टूल्स – आसान भाषा में।',
    'Seepage on a wall, a dripping tap, rust on the gate? Describe it in your own words and we’ll suggest the right fix.':
        'दीवार में सीलन, टपकता नल, गेट पर जंग? अपने शब्दों में लिखें – हम सही उपाय बताएँगे।',
    'CPVC and uPVC water lines, SWR drainage, borewell column and casing pipes, water tanks, valves and solvent cement – from the brands plumbers trust. Not sure which pipe? Start with the guide below.':
        'CPVC और uPVC पानी की लाइन, SWR ड्रेनेज, बोरवेल कॉलम और केसिंग पाइप, पानी की टंकी, वाल्व और सॉल्वेंट सीमेंट – प्लंबर के भरोसेमंद ब्रांड। कौन-सा पाइप लें, पता नहीं? नीचे दी गई गाइड से शुरू करें।',
    'Pick the job. We’ll show the right type of pipe, the products to look at and what to tell us so you get the right sizes.':
        'काम चुनें – हम सही पाइप, देखने लायक प्रोडक्ट और सही साइज़ के लिए क्या बताना है, यह दिखाएँगे।',
    'Leaking roof? Damp wall? Dripping pipe? Loose tile? Tell us the job and we’ll show you exactly what fixes it – from the brands every mistri trusts.':
        'छत टपक रही है? दीवार में सीलन? पाइप लीक? टाइल ढीली? काम बताइए – हम दिखाएँगे कि उसे क्या ठीक करेगा, हर मिस्त्री के भरोसेमंद ब्रांड से।',
    '1 · Pick the problem. 2 · Tell us how big it is. We’ll show the products that fix it – tap any one for details or to compare.':
        '1 · समस्या चुनें। 2 · बताएँ काम कितना बड़ा है। हम सही प्रोडक्ट दिखाएँगे – डिटेल या तुलना के लिए टैप करें।',
    'Painting a room, stopping a leak or planning a bathroom? Start here – simple steps, the right products, and a WhatsApp away if you get stuck.':
        'कमरा पेंट करना है, लीकेज रोकना है या बाथरूम बनाना है? यहाँ से शुरू करें – आसान स्टेप, सही प्रोडक्ट, और अटकें तो बस एक WhatsApp दूर।',
    'Open every day · 9 AM – 9 PM. Come in for honest advice, see the products in person and get your shade tinted while you wait.':
        'हर दिन खुला · सुबह 9 से रात 9 बजे तक। आइए, ईमानदार सलाह लें, प्रोडक्ट खुद देखें और अपना शेड सामने तैयार करवाएँ।',
    'Open every day · 9 AM – 9 PM. Ask on WhatsApp or drop in – here’s what we do for you.':
        'हर दिन खुला · सुबह 9 से रात 9 बजे तक। WhatsApp पर पूछें या दुकान पर आएँ – हम आपके लिए यह करते हैं।',
    'Pick a wall, pick a colour and watch the room change. Or upload a photo of your own room or house and tap a wall to paint it. Then visit us – we tint your shade on our Shalimar colour machine while you wait.':
        'दीवार चुनें, रंग चुनें और कमरा बदलता देखें। या अपने कमरे या घर की फ़ोटो डालें और दीवार पर टैप करके रंग देखें। फिर दुकान पर आएँ – हम शालीमार मशीन पर आपका शेड सामने तैयार करते हैं।',
    'Three great paint houses under one roof – Asian Paints, Shalimar and British Paints. Choose a house to explore its full range, or let us find the right paint from each.':
        'तीन बड़े पेंट ब्रांड एक ही छत के नीचे – एशियन पेंट्स, शालीमार और ब्रिटिश पेंट्स। ब्रांड चुनें या हमें आपके लिए सही पेंट ढूँढने दें।',
    'Tell us what you are painting and what matters most – we’ll show the product we would recommend from each paint house.':
        'बताइए क्या पेंट करना है और आपके लिए क्या ज़रूरी है – हम हर ब्रांड से सही प्रोडक्ट सुझाएँगे।',
})
HI.update({
    # Dec 2026: paints spin, pipes systems, find a pro
    'Find a Pro': 'कारीगर खोजें', 'Coming soon': 'जल्द आ रहा है', 'Ask on WhatsApp': 'WhatsApp पर पूछें',
    'Turn the wheel, ' + G + 'find your finish</span>': 'घुमाइए और ' + G + 'अपना पेंट चुनिए</span>',
    'Interior': 'इंटीरियर', 'Exterior': 'एक्सटीरियर', 'Waterproofing': 'वॉटरप्रूफिंग', 'Enamel &amp; Metal': 'इनेमल और मेटल', 'Wood': 'लकड़ी',
    'Follow the ' + G + 'water</span>': 'पानी का ' + G + 'रास्ता देखिए</span>',
    'Three systems. ' + G + 'Every fitting.</span>': 'तीन सिस्टम। ' + G + 'हर फिटिंग।</span>',
    'Pick the job, ' + G + 'we’ll point the pipe</span>': 'काम चुनिए, ' + G + 'हम सही पाइप बताएँगे</span>',
    'Send us your ' + G + 'fitting list</span>': 'अपनी ' + G + 'फिटिंग लिस्ट भेजें</span>',
    'CPVC pipes &amp; fittings': 'CPVC पाइप और फिटिंग', 'UPVC pipes &amp; fittings': 'UPVC पाइप और फिटिंग', 'SWR pipes &amp; fittings': 'SWR पाइप और फिटिंग',
    'Hot &amp; cold water': 'गरम और ठंडा पानी', 'Cold water &amp; tank lines': 'ठंडा पानी और टंकी लाइन', 'Drainage – soil, waste &amp; rain-water': 'ड्रेनेज – शौचालय, गंदा पानी और बारिश का पानी',
    'Fittings we keep': 'हमारे पास फिटिंग', 'See the three systems': 'तीनों सिस्टम देखें', 'Send a fitting list': 'फिटिंग लिस्ट भेजें',
    'Companies we work with': 'जिन कंपनियों का माल हम रखते हैं',
    'The right hands ' + G + 'for the job</span>': 'हर काम के लिए ' + G + 'सही कारीगर</span>',
    'Get listed ' + G + 'here</span>': 'यहाँ ' + G + 'अपना नाम जुड़वाएँ</span>',
    'Painters': 'पेंटर', 'Plumbers': 'प्लंबर', 'Carpenters': 'कारपेंटर', 'Electricians': 'इलेक्ट्रीशियन',
    'Send my details': 'मेरी जानकारी भेजें',
})

G = '<span class="gold">'
HI.update({
    # round 7: Shalimar first, trust, reviews, voice list
    'Trusted by Ujjain ' + G + 'since 1997</span>': '1997 से ' + G + 'उज्जैन का भरोसा</span>',
    'Shalimar Paints – ' + G + 'India’s oldest paint brand</span>': 'शालीमार पेंट्स – ' + G + 'भारत का सबसे पुराना पेंट ब्रांड</span>',
    'Three paint houses, ' + G + 'one counter</span>': 'तीन पेंट ब्रांड, ' + G + 'एक काउंटर</span>',
    'Two taps. ' + G + 'Your perfect paint.</span>': 'बस दो टैप. ' + G + 'आपका सही पेंट.</span>',
    G + 'The Shalimar Collection</span>': G + 'शालीमार कलेक्शन</span>',
    'A century of colour, ' + G + 'at an honest value</span>': 'सौ साल से ज़्यादा का अनुभव, ' + G + 'सही दाम में बेहतरीन क्वालिटी</span>',
    'Paint with a ' + G + 'story</span>': 'हर पेंट की ' + G + 'अपनी कहानी</span>',
    'Every city has a story. ' + G + 'Every colour has a home.</span>': 'हर शहर की एक कहानी. ' + G + 'हर रंग का एक घर.</span>',
    'Protection, ' + G + 'measured in years</span>': 'सालों तक ' + G + 'पक्की सुरक्षा</span>',
    G + 'The British Paints Collection</span>': G + 'ब्रिटिश पेंट्स कलेक्शन</span>',
    'The best of ' + G + 'British Paints</span>': G + 'ब्रिटिश पेंट्स</span> के ख़ास प्रोडक्ट',
    G + 'The Asian Paints Collection</span>': G + 'एशियन पेंट्स कलेक्शन</span>',
    'The best of ' + G + 'Asian Paints</span>': G + 'एशियन पेंट्स</span> के ख़ास प्रोडक्ट',
    'Spin through ' + G + 'every brand</span>': 'घुमाइए, ' + G + 'हर ब्रांड देखिए</span>',
    'All products, ' + G + 'by job</span>': 'सारे प्रोडक्ट, ' + G + 'काम के हिसाब से</span>',
    'Turn the wheel, ' + G + 'find your fitting</span>': 'पहिया घुमाइए, ' + G + 'अपनी फ़िटिंग चुनिए</span>',
    'Builder ' + G + 'Abrasives &amp; Tools</span>': 'बिल्डर ' + G + 'अब्रेसिव और टूल्स</span>',
    'Read what customers say': 'ग्राहकों की राय पढ़ें', 'Read our Google reviews': 'हमारे Google रिव्यू पढ़ें',
    'Write a review': 'रिव्यू लिखें', 'Explore Shalimar': 'शालीमार देखें', 'Colours of India': 'कलर्स ऑफ़ इंडिया',
    'See full details': 'पूरी जानकारी देखें', 'Find my paint': 'मेरा पेंट ढूँढें', 'Paint calculator': 'पेंट कैलकुलेटर',
    'Enter the Paint Atelier': 'पेंट कलेक्शन देखें', 'Try colours on a wall': 'दीवार पर रंग आज़माएँ',
    'Genuine brands only': 'सिर्फ़ असली ब्रांड', 'Advice before you buy': 'ख़रीदने से पहले सलाह',
    'Shades, mixed for you': 'आपके लिए शेड तैयार', 'Homes and sites alike': 'घर हो या साइट',
    'Prepare my message': 'मेरा मैसेज तैयार करें', 'Copy message': 'मैसेज कॉपी करें',
    'Reserve on WhatsApp': 'WhatsApp पर बुक करें', 'Ask for a shade': 'शेड के बारे में पूछें',
    'Open the Colour Studio': 'कलर स्टूडियो खोलें', 'Try it in the Colour Studio': 'कलर स्टूडियो में आज़माएँ',
    'Explore the range': 'पूरी रेंज देखें', 'Premium technology': 'प्रीमियम टेक्नोलॉजी', 'Honest value': 'सही दाम, बेहतर क्वालिटी',
    'Warranties up to 16 years': '16 साल तक की वारंटी', 'Tinted at our shop': 'हमारी दुकान पर टिंटिंग',
    '1 · What are you painting?': '1 · आप क्या पेंट कर रहे हैं?', '2 · What matters most?': '2 · आपके लिए सबसे ज़रूरी क्या है?',
    'Bedroom &amp; living room': 'बेडरूम और लिविंग रूम', 'Kids’ room &amp; kitchen': 'बच्चों का कमरा और किचन',
    'A quick budget repaint': 'कम बजट में दोबारा पेंट', 'Walls facing heavy rain or sun': 'तेज़ बारिश या धूप वाली दीवारें',
    'Roof &amp; terrace': 'छत और टैरेस', 'Damp walls inside': 'अंदर की सीलन वाली दीवारें', 'Floors &amp; parking': 'फ़र्श और पार्किंग',
    'Wooden furniture &amp; doors': 'लकड़ी का फ़र्नीचर और दरवाज़े', 'Metal gates &amp; grills': 'लोहे के गेट और ग्रिल',
    'The most beautiful finish': 'सबसे सुंदर फ़िनिश', 'The longest protection': 'सबसे लंबी सुरक्षा', 'Best value for money': 'पैसे की पूरी वसूली',
    'Easy to wipe clean': 'आसानी से साफ़ हो', 'Low smell, safe for family': 'कम गंध, परिवार के लिए सुरक्षित',
    'Interior Walls': 'अंदर की दीवारें', 'Exterior Walls': 'बाहर की दीवारें', 'Primers &amp; Putty': 'प्राइमर और पुट्टी',
    'Wood Finishes': 'लकड़ी की फ़िनिश', 'Painter’s Kit': 'पेंटर किट',
    'Cutting &amp; Grinding': 'कटिंग और ग्राइंडिंग', 'Drilling &amp; Fixing': 'ड्रिलिंग और फ़िक्सिंग', 'Sanding &amp; Polishing': 'सैंडिंग और पॉलिशिंग',
    'Painting Tools': 'पेंटिंग टूल्स', 'Hand Tools': 'हैंड टूल्स', 'Measuring &amp; Levelling': 'नाप और लेवल',
    'Safety &amp; Welding': 'सेफ़्टी और वेल्डिंग', 'Tapes, Sealing &amp; Chemicals': 'टेप, सीलिंग और केमिकल',
    'Gate, Door &amp; Iron Fittings': 'गेट, दरवाज़े और लोहे की फ़िटिंग', 'Ropes, Pipes &amp; Site Supplies': 'रस्सी, पाइप और साइट का सामान',
    'Speak your list': 'अपनी लिस्ट बोलिए', 'Speak your list instead': 'लिस्ट बोलकर भेजें',
    'What are you ' + G + 'planning?</span>': 'आप क्या ' + G + 'प्लान कर रहे हैं?</span>',
    'Find your ' + G + 'perfect finish</span>': 'अपनी ' + G + 'सही फ़िनिश</span> चुनिए',
    'Myth or ' + G + 'fact?</span>': 'मिथक या ' + G + 'सच?</span>',
    'The right job, ' + G + 'at the right time</span>': 'सही काम, ' + G + 'सही समय पर</span>',
})
TAGS = 'h1|h2|h3|a|button|p|span|small|b|li'
_RX = [(re.compile(r'(<(' + TAGS + r')\b(?![^>]*data-hi)[^>]*)>(' + re.escape(k) + r')(</\2>)'), html.escape(v, quote=True)) for k, v in HI.items()]


def add_hi(text):
    for rx, v in _RX:
        text = rx.sub(lambda m: f'{m.group(1)} data-hi="{v}">{m.group(3)}{m.group(4)}', text)
    return text
