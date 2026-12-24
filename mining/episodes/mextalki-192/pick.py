from group import *
# key in the readers' lists | shown as | meaning | line it was seen in | note. Mextalki #192, first 30 minutes, 2026-12-24
S='''ah cabrón|¡ah, cabrón!|whoa!, holy crap (surprise, vulgar)|16
ahí te va|ahí te va|here you go; here it comes|239
ahora que lo pienso|ahora que lo pienso|now that I think about it|419
algo así|algo así|something like that|292
apendejarse|apendejarse|to slip up, be dumb for a moment (vulgar)|132
apretársele el ano|apretársele el ano|to be scared stiff (vulgar)|427
bien vergas|bien vergas|freaking awesome (very vulgar)|345
chingar a su madre|que chingue a su madre|she can go to hell (strong insult)|442
chingarse a alguien|chingarse a alguien|to screw someone over|265
con todo el cariño|con todo el cariño|with lots of love|328
con todo el respeto|con todo el respeto|with all due respect|303
cumplirle|cumplirle a alguien|to keep your word to someone|335
darle estilo|x|x|401
darle miedo|darle miedo|to scare someone|424
derramársele|derramársele|to spill (by accident)|7
en fachas|en fachas|dressed scruffily|392
de chocolate;ser de chocolate|(ser) de chocolate|fake, just pretend|226
en mi defensa|en mi defensa|in my defense|343
en virtual|x|x|55
eso es|¡eso es!|that's it, exactly!|438
esta es la buena|esta es la buena|this is the one, this time it works|172
estar bien cagado;estar cagado;estar cagado con|estar (bien) cagado|to be furious (vulgar)|200
estar de|estar de|to be going like... (quoting someone)|203
extenderse|extenderse|to go on at length|317
hacer una tranza|hacer una tranza|to pull a scam|252
hacerla de pedo|hacerla de pedo|to make a fuss (vulgar)|311
hacerle falta|hacerle falta|to need|474
igual y|igual y|maybe|131
importarle|importarle|to matter to someone|403
la voz de la experiencia|la voz de la experiencia|the voice of experience|130
manchar el nombre|x|x|451
metérsela a alguien|metérsela a alguien|to rip someone off (vulgar)|252
mira nada más|mira nada más|just look at that|450
mitad y mitad|mitad y mitad|half and half|69
no le hace|no le hace|it doesn't matter|165
ojalá y|ojalá y|hopefully|81
para chingar|(nada más) para chingar|just to be a pain (vulgar)|149
ponerle peros a|ponerle peros a algo|to find fault with something|166
por ley|por ley|without fail, as a rule|37
por si las dudas|x|x|1
prenderle|x|x|318
quedarse de huevos|quedarse de huevos|to be left stunned (vulgar)|415
quedarse así|quedarse así|to be left like that|192
que se diga algo de alguien|(ya) que se diga|let it be said (your turn to treat)|287
qué asco|¡qué asco!|how disgusting!|452
qué es eso de|¿qué es eso de...?|what's this ... thing?|152
qué pasó|¿qué pasó?|what happened?|470
ropa dominguera|la ropa dominguera|lazy Sunday clothes|400
sabes qué|¿sabes qué?|you know what?|246
sin tapujos|sin tapujos|openly, holding nothing back|3
solo que|solo que|it's just that, except that|211
te juro|te juro|I swear|418
tener pedo|tener pedo con|to mind, have a problem with (vulgar)|280
tener razón|tener razón|to be right|137
tener un punto|tener un punto|to have a point|209
tener un roce|tener un roce|to have a run-in|20
todo un|todo un (proceso)|quite a..., a whole...|53
venirse|vente|come on, come along|193
verse pendejo|x|x|212
ves que|¿ves que...?|you know how...?|113
a la otra|a la otra|next time|346
ir y venir|voy y vengo|I'll be right back|165
lo más seguro es que|lo más seguro es que|most likely|448
no creo|no creo|I don't think so|126
por cualquier cosa|por cualquier cosa|just in case|38
por decir algo|por decir algo|just to say something, for example|240
ya casi|ya casi|almost, nearly there|138
ya ni modo|(ya) ni modo|oh well, nothing you can do|101
en lugar de|en lugar de|instead of|279
de regreso|de regreso|back, on the way back|122
en línea|en línea|online|59
a ver si|a ver si|let's see if|380
esas cosas no se hacen|eso no se hace|you just don't do that|443
pues ya|pues ya|and that was that|161
incrustársela a alguien|incrustársela a alguien|to con someone (vulgar)|250
cómo es que|¿cómo es que...?|how come...?|356
y yo|y yo así de...|and I was like...|188'''
M='''mano|mano|bro, dude|7|your card: hand
equis|equis|whatever, doesn't matter|285|x
total|total (que)|so anyway, in the end|119|not "total" here
eso|¡eso!|there we go! (cheering)|1|x
prendido|prendido|fired up, worked up|352|your card: turned on (a device)
toma|toma|here, take this|191|your card: dose
va|va|okay, deal|100|x
bien|bien (+ adjective)|really, very|199|not "well" here
papel|los papeles|documents, paperwork|29|your card: role
forma|la forma|a form to fill in|104|your card: way
cabrón|cabrón|dude, man (to a friend, vulgar)|258|your card: really tough
listo|listo|done, all set|35|your card: ready; clever
traer|traer (ropa)|to be wearing|394|your card: to bring
luego|¿y luego?|and then what?|162|x
échale|¡échale!|go for it!|327|x
marcar|marcar|to say, state (on a page)|30|your card: to dial; to mark
bola|las bolas|balls, testicles (vulgar)|425|x
frente a|frente a|in front of|213|your card: in charge of
cristiano|cristiano|evangelical Christian|310|x
novio|la novia|girlfriend|25|x
huevo|los huevos|balls, testicles (vulgar)|425|x
sonarle|sonarle a alguien|to sound to you like|20|your card: to ring a bell'''
W='''ciscado|ciscado|spooked, wary after a bad experience|39
facha|las fachas|scruffy clothes|394
fachoso|fachoso|scruffy|404
juzgado|el juzgado|civil registry court (for weddings)|191
juez|el juez, la jueza|judge|371
acta|el acta (de nacimiento)|(birth) certificate|32
trámite|el trámite|paperwork, red tape|1
tranza|la tranza|a scam|252
atorar|atorar|to catch out, trip up|150
retén|el retén|police checkpoint|159
propina|la propina|tip (for service)|275
mesero|el mesero|waiter|299
sellar|sellar|to stamp|121
sermón|el sermón|a telling-off, lecture|471
traumado|traumado|scarred by something (casual)|45
prevenido|prevenido|on guard, prepared|42
prevenir|prevenir|to take precautions|44
queja|la queja|complaint|437
quejarse de que|quejarse de|to complain|262
agendar una cita|agendar una cita|to book an appointment|484
comprobante de domicilio|el comprobante de domicilio|proof of address|177
ine|la INE|the Mexican voter ID card|32
kermés|la kermés|school or church fair|215
chisme|el chisme|gossip, juicy story|322
dicho|un dicho|a saying|292
destapar|destapar|to open (a bottle)|11
espuma|la espuma|foam|12
chela|x|x|1
chelear|chelear|to have some beers|1
artesanal|(cerveza) artesanal|craft beer|338
platicar|platicar|to chat, tell|274
grosería|x|x|334
manchar|manchar|to stain, tarnish|451
dependencia|la dependencia|government office|22
hincapié|x|x|486
enojarse|enojarse|to get angry|430
enojado|x|x|431
molesto|molesto|annoyed|134
gringo|x|x|254
vínculo|el vínculo|tie, connection|91
negar|negar|to refuse, turn down|103
atrapar|atrapar|to catch|153
folio|el folio|reference number|140
registrar|registrar|to register|27
curso|el curso|a course|54
al lado|al lado|next door|221
el doble|el doble|double|457
dar un golpe|dar un golpe|to hit, throw a punch|49
costar|costar|to cost|457
prometido|la prometida|fiancée|25
perdonar|perdonar|to forgive|341
en ese sentido|en ese sentido|in that sense|468
acabarse|se acabó|that's it, it's over|485
ándale|x|x|40
validez|tener validez|to be legally valid|225
pagar la cuenta|pagar la cuenta|to pay the bill|286
punto débil|el punto débil|weak spot|154
excomulgado|excomulgado|kicked out of the church|320
anécdota|la anécdota|a funny story|14
decepcionado|decepcionado|disappointed|15
cómodo|cómodo|comfortable|402
calmarse|calmarse|to calm down|366'''
exec(open('../../loco/cards/pick.py').read().split("W='''")[1].split("'''",1)[1])
