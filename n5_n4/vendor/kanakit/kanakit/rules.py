"""Replacements for the romaji functions and normalize() of jaconv 0.5.0, as "old=new", separated by "|".

The order matters: a later rule also sees the results of the earlier ones.
"""


def _rules(text):
    return tuple(tuple(rule.split('=')) for rule in text.split('|'))


# dashes, tildes and quotation marks, one character each
NORMALIZE = _rules(
    '〜=ー|～=ー|’=\'|”="|“="|˗=-|֊=-|‐=-|‑=-|‒=-|–=-|⁃=-|⁻=-|₋=-|−=-|﹣=ー|－=ー|—=ー|―=-|'
    '━=ー|─=ー'
)

# hiragana to letters
KANA2ALPHABET = _rules(
    'きゃ=kya|きゅ=kyu|きょ=kyo|ぎゃ=gya|ぎゅ=gyu|ぎょ=gyo|しゃ=sha|しゅ=shu|しょ=sho|じゃ=ja|じゅ=ju|'
    'じょ=jo|ちゃ=cha|ちゅ=chu|ちょ=cho|にゃ=nya|にゅ=nyu|にょ=nyo|ひゃ=hya|ひゅ=hyu|ひょ=hyo|ふぁ=fa|'
    'ふぃ=fi|ふぇ=fe|ふぉ=fo|みゃ=mya|みゅ=myu|みょ=myo|りゃ=rya|りゅ=ryu|りょ=ryo|びゃ=bya|びゅ=byu|'
    'びょ=byo|ぴゃ=pya|ぴゅ=pyu|ぴょ=pyo|が=ga|ぎ=gi|ぐ=gu|げ=ge|ご=go|ざ=za|じ=ji|ず=zu|ぜ=ze|'
    'ぞ=zo|だ=da|ぢ=ji|づ=zu|で=de|ど=do|ば=ba|び=bi|ぶ=bu|べ=be|ぼ=bo|ぱ=pa|ぴ=pi|ぷ=pu|ぺ=pe|'
    'ぽ=po|か=ka|き=ki|く=ku|け=ke|こ=ko|さ=sa|し=shi|す=su|せ=se|そ=so|た=ta|ち=chi|つ=tsu|'
    'て=te|と=to|な=na|に=ni|ぬ=nu|ね=ne|の=no|は=ha|ひ=hi|ふ=fu|へ=he|ほ=ho|ま=ma|み=mi|む=mu|'
    'め=me|も=mo|ら=ra|り=ri|る=ru|れ=re|ろ=ro|や=ya|ゆ=yu|よ=yo|わ=wa|ゐ=wi|を=wo|ゑ=we|ゔぁ=va|'
    'ゔぃ=vi|ゔぅ=vuu|ゔぇ=ve|ゔぉ=vo|ゃ=ya|ゅ=yu|ょ=yo|ぁ=a|ぃ=i|ぅ=u|ぇ=e|ぉ=o|ゎ=wa|ゔ=vu|ヵ=ka'
)

# letters to hiragana
ALPHABET2KANA = _rules(
    'tch=っch|bb=っb|cc=っc|dd=っd|ff=っf|gg=っg|hh=っh|jj=っj|kk=っk|ll=っl|mm=っm|pp=っp|'
    'qq=っq|rr=っr|ss=っs|tt=っt|vv=っv|ww=っw|xx=っx|yy=っy|zz=っz|kya=きゃ|kyi=きぃ|kyu=きゅ|'
    'kye=きぇ|kyo=きょ|gya=ぎゃ|gyi=ぎぃ|gyu=ぎゅ|gye=ぎぇ|gyo=ぎょ|sha=しゃ|shi=し|shu=しゅ|she=しぇ|'
    'sho=しょ|sya=しゃ|syi=しぃ|syu=しゅ|sye=しぇ|syo=しょ|zya=じゃ|zyu=じゅ|zyo=じょ|zyi=じぃ|'
    'zye=じぇ|jya=じゃ|jyi=じぃ|jyu=じゅ|jye=じぇ|jyo=じょ|dya=ぢゃ|dyi=ぢぃ|dyu=ぢゅ|dye=ぢぇ|'
    'dyo=ぢょ|cha=ちゃ|chu=ちゅ|che=ちぇ|cho=ちょ|cya=ちゃ|cyi=ちぃ|cyu=ちゅ|cye=ちぇ|cyo=ちょ|'
    'tya=ちゃ|tyi=ちぃ|tyu=ちゅ|tye=ちぇ|tyo=ちょ|tsa=つぁ|tsi=つぃ|tse=つぇ|tso=つぉ|thi=てぃ|'
    "t'i=てぃ|tha=てゃ|thu=てゅ|t'yu=てゅ|the=てぇ|tho=てょ|dha=でゃ|dhi=でぃ|d'i=でぃ|dhu=でゅ|"
    "dhe=でぇ|dho=でょ|d'yu=でゅ|twa=とぁ|twi=とぃ|twu=とぅ|twe=とぇ|two=とぉ|t'u=とぅ|dwa=どぁ|"
    "dwi=どぃ|dwu=どぅ|dwe=どぇ|dwo=どぉ|d'u=どぅ|nya=にゃ|nyi=にぃ|nyu=にゅ|nye=にぇ|nyo=にょ|"
    'hya=ひゃ|hyi=ひぃ|hyu=ひゅ|hye=ひぇ|hyo=ひょ|hwa=ふぁ|hwi=ふぃ|hwe=ふぇ|hwo=ふぉ|hwyu=ふゅ|'
    'fya=ふゃ|fyu=ふゅ|fyo=ふょ|pha=ふぁ|phi=ふぃ|phu=ふぅ|phe=ふぇ|pho=ふぉ|mya=みゃ|myi=みぃ|'
    'myu=みゅ|mye=みぇ|myo=みょ|rya=りゃ|ryi=りぃ|ryu=りゅ|rye=りぇ|ryo=りょ|bya=びゃ|byi=びぃ|'
    'byu=びゅ|bye=びぇ|byo=びょ|pya=ぴゃ|pyi=ぴぃ|pyu=ぴゅ|pye=ぴぇ|pyo=ぴょ|vyi=ゔぃ|vyu=ゔゅ|'
    'vye=ゔぇ|vyo=ゔょ|wye=ゑ|kwa=くぁ|kwi=くぃ|kwu=くぅ|kwe=くぇ|kwo=くぉ|gwa=ぐぁ|gwi=ぐぃ|gwu=ぐぅ|'
    'gwe=ぐぇ|gwo=ぐぉ|swa=すぁ|swi=すぃ|swu=すぅ|swe=すぇ|swo=すぉ|zwa=ずぁ|zwi=ずぃ|zwu=ずぅ|'
    'zwe=ずぇ|zwo=ずぉ|vya=ゔゃ|xtu=っ|xtsu=っ|ltu=っ|ltsu=っ|xya=ゃ|lya=ゃ|xyu=ゅ|lyu=ゅ|'
    'xyo=ょ|lyo=ょ|wha=うぁ|whi=うぃ|whu=う|whe=うぇ|who=うぉ|xwa=ゎ|lwa=ゎ|lyi=ぃ|xyi=ぃ|lye=ぇ|'
    'xye=ぇ|xka=ヵ|lka=ヵ|xke=ヶ|lke=ヶ|tsu=つ|nn=ん|ja=じゃ|ji=じ|ju=じゅ|je=じぇ|jo=じょ|ga=が|'
    'gi=ぎ|gu=ぐ|ge=げ|go=ご|za=ざ|zi=じ|zu=ず|ze=ぜ|zo=ぞ|da=だ|di=ぢ|du=づ|de=で|do=ど|va=ゔぁ|'
    'vi=ゔぃ|vu=ゔ|ve=ゔぇ|vo=ゔぉ|ba=ば|bi=び|bu=ぶ|be=べ|bo=ぼ|pa=ぱ|pi=ぴ|pu=ぷ|pe=ぺ|po=ぽ|'
    'ka=か|ki=き|ku=く|ke=け|ko=こ|qa=くぁ|qi=くぃ|qu=く|qe=くぇ|qo=くぉ|ca=か|cu=く|co=こ|ci=し|'
    'ce=せ|sa=さ|si=し|su=す|se=せ|so=そ|ta=た|chi=ち|ti=ち|tu=つ|te=て|to=と|na=な|ni=に|nu=ぬ|'
    'ne=ね|no=の|ha=は|hi=ひ|fu=ふ|hu=ふ|he=へ|ho=ほ|fa=ふぁ|fi=ふぃ|fe=ふぇ|fo=ふぉ|ma=ま|mi=み|'
    'mu=む|me=め|mo=も|ra=ら|ri=り|ru=る|re=れ|ro=ろ|la=ら|li=り|lu=る|le=れ|lo=ろ|ya=や|yu=ゆ|'
    "yo=よ|ye=いぇ|wa=わ|wi=うぃ|wyi=ゐ|wu=う|wo=を|oh=おお|xa=ぁ|xi=ぃ|xu=ぅ|xe=ぇ|xo=ぉ|n'=ん|"
    'xn=ん|m=ん'
)

# hiragana to the sounds of Julius
HIRAGANA2JULIUS = _rules(
    'う゛ぁ= b a|う゛ぃ= b i|う゛ぇ= b e|う゛ぉ= b o|う゛ゅ= by u|ぅ゛= b u|あぁ= a a|いぃ= i i|'
    'いぇ= i e|いゃ= y a|うぅ= u:|えぇ= e e|おぉ= o:|かぁ= k a:|きぃ= k i:|くぅ= k u:|くゃ= ky a|'
    'くゅ= ky u|くょ= ky o|けぇ= k e:|こぉ= k o:|がぁ= g a:|ぎぃ= g i:|ぐぅ= g u:|ぐゃ= gy a|'
    'ぐゅ= gy u|ぐょ= gy o|げぇ= g e:|ごぉ= g o:|さぁ= s a:|しぃ= sh i:|すぅ= s u:|すゃ= sh a|'
    'すゅ= sh u|すょ= sh o|せぇ= s e:|そぉ= s o:|ざぁ= z a:|じぃ= j i:|ずぅ= z u:|ずゃ= zy a|'
    'ずゅ= zy u|ずょ= zy o|ぜぇ= z e:|ぞぉ= z o:|たぁ= t a:|ちぃ= ch i:|つぁ= ts a|つぃ= ts i|'
    'つぅ= ts u:|つゃ= ch a|つゅ= ch u|つょ= ch o|つぇ= ts e|つぉ= ts o|てぇ= t e:|とぉ= t o:|'
    'だぁ= d a:|ぢぃ= j i:|づぅ= d u:|づゃ= zy a|づゅ= zy u|づょ= zy o|でぇ= d e:|どぉ= d o:|'
    'なぁ= n a:|にぃ= n i:|ぬぅ= n u:|ぬゃ= ny a|ぬゅ= ny u|ぬょ= ny o|ねぇ= n e:|のぉ= n o:|'
    'はぁ= h a:|ひぃ= h i:|ふぅ= f u:|ふゃ= hy a|ふゅ= hy u|ふょ= hy o|へぇ= h e:|ほぉ= h o:|'
    'ばぁ= b a:|びぃ= b i:|ぶぅ= b u:|ふゃ= hy a|ぶゅ= by u|ふょ= hy o|べぇ= b e:|ぼぉ= b o:|'
    'ぱぁ= p a:|ぴぃ= p i:|ぷぅ= p u:|ぷゃ= py a|ぷゅ= py u|ぷょ= py o|ぺぇ= p e:|ぽぉ= p o:|'
    'まぁ= m a:|みぃ= m i:|むぅ= m u:|むゃ= my a|むゅ= my u|むょ= my o|めぇ= m e:|もぉ= m o:|'
    'やぁ= y a:|ゆぅ= y u:|ゆゃ= y a:|ゆゅ= y u:|ゆょ= y o:|よぉ= y o:|らぁ= r a:|りぃ= r i:|'
    'るぅ= r u:|るゃ= ry a|るゅ= ry u|るょ= ry o|れぇ= r e:|ろぉ= r o:|わぁ= w a:|をぉ= o:|'
    'う゛= b u|でぃ= d i|でぇ= d e:|でゃ= dy a|でゅ= dy u|でょ= dy o|てぃ= t i|てぇ= t e:|'
    'てゃ= ty a|てゅ= ty u|てょ= ty o|すぃ= s i|ずぁ= z u a|ずぃ= z i|ずぅ= z u|ずゃ= zy a|'
    'ずゅ= zy u|ずょ= zy o|ずぇ= z e|ずぉ= z o|きゃ= ky a|きゅ= ky u|きょ= ky o|しゃ= sh a|'
    'しゅ= sh u|しぇ= sh e|しょ= sh o|ちゃ= ch a|ちゅ= ch u|ちぇ= ch e|ちょ= ch o|とぅ= t u|'
    'とゃ= ty a|とゅ= ty u|とょ= ty o|どぁ= d o a|どぅ= d u|どゃ= dy a|どゅ= dy u|どょ= dy o|'
    'どぉ= d o:|にゃ= ny a|にゅ= ny u|にょ= ny o|ひゃ= hy a|ひゅ= hy u|ひょ= hy o|みゃ= my a|'
    'みゅ= my u|みょ= my o|りゃ= ry a|りゅ= ry u|りょ= ry o|ぎゃ= gy a|ぎゅ= gy u|ぎょ= gy o|'
    'ぢぇ= j e|ぢゃ= j a|ぢゅ= j u|ぢょ= j o|じぇ= j e|じゃ= j a|じゅ= j u|じょ= j o|びゃ= by a|'
    'びゅ= by u|びょ= by o|ぴゃ= py a|ぴゅ= py u|ぴょ= py o|うぁ= u a|うぃ= w i|うぇ= w e|'
    'うぉ= w o|ふぁ= f a|ふぃ= f i|ふぅ= f u|ふゃ= hy a|ふゅ= hy u|ふょ= hy o|ふぇ= f e|ふぉ= f o|'
    'あ= a|い= i|う= u|え= e|お= o|か= k a|き= k i|く= k u|け= k e|こ= k o|さ= s a|し= sh i|'
    'す= s u|せ= s e|そ= s o|た= t a|ち= ch i|つ= ts u|て= t e|と= t o|な= n a|に= n i|'
    'ぬ= n u|ね= n e|の= n o|は= h a|ひ= h i|ふ= f u|へ= h e|ほ= h o|ま= m a|み= m i|'
    'む= m u|め= m e|も= m o|ら= r a|り= r i|る= r u|れ= r e|ろ= r o|が= g a|ぎ= g i|'
    'ぐ= g u|げ= g e|ご= g o|ざ= z a|じ= j i|ず= z u|ぜ= z e|ぞ= z o|だ= d a|ぢ= j i|'
    'づ= z u|で= d e|ど= d o|ば= b a|び= b i|ぶ= b u|べ= b e|ぼ= b o|ぱ= p a|ぴ= p i|'
    'ぷ= p u|ぺ= p e|ぽ= p o|や= y a|ゆ= y u|よ= y o|わ= w a|ゐ= i|ゑ= e|ん= N|っ= q|ぁ= a|'
    'ぃ= i|ぅ= u|ぇ= e|ぉ= o|ゎ= w a'
)

# then, after the long vowels
JULIUS_LONG = _rules(
    'o u=o:|ー=:|〜=:|−=:|-=:|を= o'
)
