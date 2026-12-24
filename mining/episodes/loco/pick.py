from group import *
# key in the readers' lists | shown as | meaning | line it was seen in | note. Loco México Mágico, 2026-12-24
S='''a huevo|a huevo|hell yes, damn right (vulgar)|122
a cada rato|a cada rato|all the time, constantly|389
así mero|así mero|exactly, just like that|130
allá mero|allá mero|right there, that very place|12
ser buen pedo|ser buen pedo|to be really nice, good company (vulgar)|237
ser buena onda|ser buena onda|to be nice, cool|237
finísima persona|finísima persona|a really fine person (often joking)|33
dar el gatazo|dar el gatazo|to pass for the real thing|380
hacer un paro|hacer un paro|to help out, do a favor|434
hacerle la plática a alguien|hacerle la plática a alguien|to strike up a chat with someone|254
hacérsele agua la boca|hacérsele agua la boca|to make your mouth water|285
haz de cuenta que|haz de cuenta que|picture this, it's like...|81
con eso te digo todo|con eso te digo todo|that tells you everything|285
entre más más|entre más..., más...|the more..., the more...|340
ese pedo|ese pedo|that kind of stuff (vulgar)|131
esta madre|esta madre|this damn thing (vulgar)|220
estar clavado en|estar clavado en algo|to be hooked on something|467
haber de + infinitivo|haber de + verb (ha de ser)|must be, probably is|295
hacerle|¿cómo le hacen?|how do they do it? (hacerle = to manage)|468
bien pinche|bien pinche (+ adjective)|really damn... (vulgar)|440
chinga tu madre|chinga tu madre|fuck you (strong insult)|317
qué me ves|¿qué me ves?|what are you looking at?|502
no manches|no manches|no way!, come on! (mild)|173
palabras mayores|palabras mayores|a big deal, serious stuff|241
pasado de lanza|(estar) pasado de lanza|insanely good, over the top (praise here)|299
pasar el rato|pasar el rato|to hang out, pass the time|253
qué envidia|¡qué envidia!|I'm so jealous!|15
robarse la atención|robarse la atención|to steal the show|393
saberle a|saberle a algo|to know how to do or use something|165
secreto a voces|un secreto a voces|an open secret|306
su madre|¡su madre!|holy crap! (vulgar)|352
a la verga|a la verga|fuck!, fuck it (very vulgar)|354|ear: the transcript says "que la verga"
tener poco que|tener poco que|to have only just (come out, started)|44
tomar vuelo|tomar vuelo|to take off, gain momentum|397
valer madre|valer madre|to be worthless (vulgar)|390
valerle un cacahuate|valerle un cacahuate a alguien|to not give a damn|30
en resumidas cuentas|en resumidas cuentas|in short, to sum up|82
dato curioso|un dato curioso|a fun fact|105
entre comillas|entre comillas|in quotes, so-called|54
el buen + nombre|el buen (+ name)|good old...|28
un saludo a|un saludo a...|a shout-out to...|32
hacer ver mal a alguien|hacer ver mal a alguien|to make someone look bad|483
publicidad engañosa|publicidad engañosa|false advertising|62
por así llamarlo|por así llamarlo|so to speak, if you can call it that|496
llevar al siguiente nivel|llevar al siguiente nivel|to take to the next level|22
una cosa es y otra cosa es|una cosa es... y otra cosa es...|it's one thing to..., another to...|329
no poder no + infinitivo|no puedo no (+ verb)|I can't not..., I can't help...|312
y aparte|y aparte|and on top of that|21
nada más que|nada más que|except that, it's just that|426
lograr su cometido|lograr su cometido|to do its job, achieve its aim|157
llegar lejos|llegar lejos|to go far, be successful|394
todo lo que quieras|todo lo que quieras|as much as you want|287
lo que quieras|lo que quieras|whatever you like, you name it|317
y más|y más (con)|even more so|440
quién sabe|quién sabe|who knows|409
qué tan difícil puede ser|¿qué tan difícil puede ser?|how hard can it be?|146
no tener idea|no tener idea|to have no idea|449
sí no|sí, no, no|yeah, totally (this "no" agrees)|528
ir por|ir por algo|to go get something|430
llevar y traer|llevar y traer|to drive someone there and back|436
causar conmoción|causar conmoción|to cause a stir|136
ya hasta|ya hasta|to the point that even...|511
hay que decir que|hay que decir que|it has to be said that|275
de alguna manera|de alguna manera|somehow, in some way|483
sacar el enojo|sacar el enojo|to let out your anger|353
de litro|de litro|liter-sized|233
otra cosa|ser otra cosa|to be something else|551
tener una reputación de|tener una reputación de|to have a reputation for|244
en tu opinión|en tu opinión|in your opinion|471
hacer sentir mal a alguien|hacer sentir mal a alguien|to make someone feel bad|336
quinceañera|la quinceañera|girl turning fifteen; her party|140'''
M='''acá|acá (muy) + adjective|like, all... (slang, showy)|161|your card: here
agarrar|agarrar a alguien|to get, recruit someone|126|your card: to grab
fijarse|fíjate|how about that, imagine|120|your card: to notice
fuerte|fuerte|serious, intense (a problem)|531|your card: strong
grande|ya grande|getting on in years, old|395|your card: big
medio|medio (+ adjective)|kind of, sort of|56|your card: middle; means
chingón|¡qué chingón!|awesome|161|x
rendir|rendir|to last, go a long way|443|your card: to render, yield
salir|salir (en una película)|to appear, be in (a film)|374|your card: to leave, go out
toma|la toma|shot (in a film)|463|your card: dose
trompo|el trompo (de pastor)|the vertical spit for taco meat|53|your card: spinning top
siempre que|siempre que|whenever|538|your card: as long as
cabrón|¡cabrón!|damn! (or an insult)|265|your card: really tough
madre|madres|stuff, crap (vulgar)|425|you have: una madre
echarse|echarse algo|to knock out, do (a task, casually)|167|x
puro|puro (cigar)|a cigar|101|you have: puro = only
mañana|la mañana|morning|248|your card: tomorrow
ganar|ganar|to gain|95|your card: to win; to earn
porquería|una porquería|a piece of crap|175|your card: filth, junk
regalar|regalar|to give away for free|442|x
encargar|encargar (una tarea)|to assign (homework)|217|your card: to entrust; to order
apoyar|apoyar|to support|16|x
gratis|gratis|free|274
bizco|bizco|cross-eyed|501
llegar|llegar a (un nivel)|to reach|68|x
cuarto|el cuarto|bedroom|540|x
ahí|ahí medio|so-so, sort of|380|your card: there'''
W='''acarreado|un acarreado|someone bused in to a political rally|415
caguama|la caguama|a big (one liter) beer|232
chambear|chambear|to work (slang)|259
chilango|chilango|person from Mexico City|346
jarocho|jarocho|person from Veracruz|198
costeño|costeño|from the coast|382
gringo|gringo|American|450
despensa|la despensa|free pack of basic groceries|413
espectacular|un espectacular|a billboard|47
espoilear|espoilear|to spoil (give away the plot)|99
flota|la flota|the gang, the crew|134
grosero|grosero|rude|326
grosería|una grosería|a swear word|316
malhablado|malhablado|foul-mouthed|329
junior|un junior|spoiled rich kid|532
maleducar|maleducar|to spoil, bring up badly|541
modales|los modales|manners|332
neblina|la neblina|fog|356
peli|la peli|movie|542
platillo|un platillo|a dish (food)|275
quincena|la quincena|two weeks' pay period|434
sonso|sonso (zonzo)|silly, dumb|59|ear: the transcript says "soba"
bobo|bobo|silly, dumb|58
bobada|una bobada|a silly thing, nonsense|177
tina|la tina|bathtub|100
trama|la trama|the plot|470
vocho|el vocho|VW Beetle|51
trajinera|la trajinera|flat, colorful boat (Xochimilco)|52
torito|el torito|sweet Veracruz liquor drink|203
convocar|convocar|to call together|412
cacerola|la cacerola|big cooking pot|272
culpar|culpar|to blame|438
alcalde|el alcalde|mayor|83
gobernador|el gobernador|governor|87
feriado|feriado|holiday (day off)|545
chistoso|chistoso|funny|480
suburbio|el suburbio|suburb|461
furia|la furia|fury|353
jabón de trastes|el jabón de trastes|dish soap|441
entretener|entretener|to entertain|157
despojar de|despojar de|to strip of|31
burlarse de|burlarse de|to make fun of|459
fino|fino|classy, fine|33
improvisado|improvisado|makeshift|154
canasta|la canasta|basket|418
caldoso|caldoso|soupy|282
grosero|x|x|349
invertir|invertir|to swap around|408
sátira|la sátira|satire|520
parodia|la parodia|spoof|465
villano|el villano|villain|456
mal hablado|x|x|302
vuelve a la vida|un vuelve a la vida|seafood cocktail for hangovers|206
arroz a la tumbada|arroz a la tumbada|soupy seafood rice from Veracruz|269
tierra caliente|tierra caliente|the hot lowlands|342
pueblo|el pueblo (indígena)|a people|26
puerto|el puerto|the port city of Veracruz|74
estadounidense|estadounidense|American|462
recurso|los recursos|money and means|148
volverse|volverse|to become|116
terminar + gerundio|terminar (+ -ando)|to end up ...ing|235
el tema de|el tema de|the matter of|399
estar bueno|estar bueno|to be good, enjoyable|63
haber + algo|x|x|1
imaginarse|imagínate|just imagine|286
qué más|¿qué más?|what else?|399
tomarse|x|x|1
comerse|comerse algo|to eat up|208
en realidad|en realidad|actually|63
y así|y así|and so on|167
y todo|y todo|and all that|190
ir a ese nivel|x|x|1
gastar en|x|x|1
llamar la atención|llamar la atención|to catch the eye|36
sonar feo|sonar feo|to sound bad|176
tener vacaciones|x|x|1
dejarlo así|dejarlo así|to leave it at that|261
enojo|el enojo|anger|353
conmoción|la conmoción|stir, commotion|137
ofender|ofender|to offend|337'''
def rows(b):
    o=[]
    for l in b.split('\n'):
        p=l.split('|')
        if p[1]=='x': continue
        o.append(dict(keys=p[0].split(';'),show=p[1],mean=p[2],line=int(p[3]),note='' if len(p)<5 or p[4]=='x' else p[4]))
    return o
GROUPS=[('Slang and idioms',rows(S)),('Words you know, new meaning',rows(M)),('Words and phrases',rows(W))]
