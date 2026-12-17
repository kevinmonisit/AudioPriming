# Ingest: annotate every word and every expression

You annotate a batch of lines from a Spanish podcast transcript, for a tool that finds i+1 sentences for a learner of Mexican and Latin American Spanish. Your labels decide which words the learner is treated as knowing, so a wrong lemma or a missed expression makes a sentence look easier or harder than it is.

## What you get

- **Header:** the source, what kind of speech it is, and a short episode summary.
- **Context before / after:** neighbouring lines. Read them to understand the lines, but don't annotate them.
- **Lines to annotate:** each line starts with its ID and speaker, then every word with its number, e.g. `968:y 969:antes 970:de`. Word numbers are what you refer to. Punctuation stays attached to words in the transcript (`neta,`), so ignore it when labelling.

## What you return

One JSON object, nothing else:

```json
{
  "words": [[968, "y", "CCONJ", null, []], [971, "neta", "NOUN", null, ["informal"]], ...],
  "expressions": [{"words": [970, 971], "form": "la neta", "category": "marcador_discursivo", "gloss": "honestly; the truth is", "mention": false}],
  "grammar": [{"words": [1203, 1204], "feature": "past_subjunctive"}]
}
```

### `words`: every word of every line to annotate, in order, none skipped

Each entry is `[number, lemma, POS, sense, flags]`.

- **lemma:** the dictionary form, lowercase. Verbs → infinitive (*fui* → *ir*, *dímelo* → *decir*). Nouns → singular. Adjectives and determiners → masculine singular. Pronouns → their own form (*me*, *lo*, *se*). Contractions keep their form (*al*, *del*). Spoken spellings get their standard lemma (*pa'* → *para*). A pronominal verb's lemma is the plain verb (*me di* → *dar*); the pronominal use goes in `expressions`.
- **POS:** one of `NOUN VERB AUX ADJ ADV PRON DET ADP CCONJ SCONJ NUM PROPN INTJ PART X`.
- **sense:** a short key `lemma/meaning` when the word is used here in a meaning a learner who knows its basic meaning would get wrong; otherwise `null`. Ask: *if I knew only this word's first dictionary meaning, would I misunderstand this line?* If yes, give a sense.
  - **Give a sense for:**
    - regional and slang meanings: *fresa* = posh → `"fresa/posh"` (its basic meaning is strawberry); *lana* = money; *feria* = small change; *camión* = bus; *ahorita* = in a while;
    - figurative uses: *rollo* = story, situation; *pesado* = annoying (of a person);
    - specialised meanings, such as paperwork, police or law: *expediente* = case file; *ventanilla* = service counter; *placa* = licence plate; *aduana* = customs (the authority).
  - **Don't give a sense for:**
    - everyday function uses of very common words: *bien* = very, *como* = like (hedge or quote), *pues* and *bueno* = well, *ya*, *¿no?* and *¿sabes?* as tags, *para* = to, *mismo* = -self, *oye* and *mira* to get attention;
    - words whose only meaning is the slang one: *chido*, *cuate*, *chamba*. Their lemma already says it; flag their register instead;
    - a meaning that belongs to an expression listed in `expressions` (*la neta*, *a huevo*, *no mames*).
- **flags** (a list, usually empty):
  - `false_friend`: looks or sounds like an English word but means something else here: *decepcionado* = disappointed, *embarazada* = pregnant, *actualmente* = currently, *realizar* = carry out, *asistir* = attend, *carpeta* = folder, *éxito* = success, *molestar* = bother, *librería* = bookshop, *constipado* = having a cold. Check every word that resembles an English one: if the English look-alike would mislead here, it's a false friend, not a cognate. A false friend usually also needs a sense.
  - `cognate`: an English speaker would get the right meaning here, by ear, without study (*gobierno*, *documento*, *oficialmente*). Not for false friends.
  - `name`: a person, place, brand or show. A name used as slang (*un Benito* = a 500-peso note) is not a name: give it a sense instead.
  - `number`: digits or number words.
  - `hesitation`: a filler sound or filler word (*eh*, *mm*, *este* used as a filler).
  - `english`: an English word.
  - `vulgar`, `informal`, `regional`: register, when it applies (*pinche* → `vulgar`; *güey* → `informal`, `regional`).
  - `mention`: the word is being talked about rather than used. This happens when a speaker:
    - defines or explains it: *gacho es como lame*;
    - asks what it means: *¿cómo podrías definir chafa?*;
    - repeats it to comment on it: *"chamba", sí, así decimos*;
    - names it as a word: *la palabra cuate*.

    Each time the word comes up in such talk, every word that's part of the mention gets the flag. A word used normally right after that talk doesn't.

### `expressions`: every multiword expression in the lines to annotate

List **every** multiword expression and grammatical construction in the lines, however basic. This is a listing task, not a judgment of what's important or hard: a separate step decides what the learner already knows. So *a veces*, *otra vez*, *para que* and *deber de + infinitivo* get listed just like *de plano* or *no mames*.

That covers:
- slang and regional phrases (*de plano*, *sin falta*);
- fixed noun phrases (*fin de semana*, *mano de obra*);
- adverbial and prepositional phrases, including basic ones (*de repente*, *a la vez*, *sin querer*, *a veces*, *otra vez*, *cada vez*);
- compound conjunctions and question words (*para que*, *en cuanto*, *aunque sea*);
- discourse markers (*a fin de cuentas*, *sin embargo*);
- periphrases (*seguir + gerundio*, *acabar de + infinitivo*, *deber de + infinitivo*);
- pronominal verbs (*irse*, *casarse*, *darse cuenta*);
- collocations.

**Leave out:**
- **Single words:** never an expression, even slang written as one word (*ahuevo*, *chido*) or a verb with a slang meaning (*atorar*). Give it a `sense` instead.
- **Plain combinations:** *ser*/*estar* + adjective, and free combinations of words that don't form a unit (*la casa*, *muy grande*).

**Expressions rarely appear in their dictionary form.** Speech bends them, so don't scan for exact phrases. For each line, ask which expressions are *inside* it, however they're bent. An expression can be:
- **conjugated**: *metí la pata*, *vas a meter la pata* → *meter la pata*;
- **split by inserted words**: *le está echando muchas ganas*, *le echa todas las ganas del mundo* → *echarle ganas*;
- **reordered, with the clitic moved**: *ganas le echó*, *échale ganas*, *hay que echarle ganas* → *echarle ganas*;
- **carried by a different pronoun**: *me tomaron el pelo*, *nos toman el pelo* → *tomarle el pelo a alguien*;
- **negated or questioned**: *no le eches ganas*, *¿le metiste la pata?*;
- **broken by a filler, repetition or a correction**: *le echó, eh, le echó ganas*;
- **cut short**: the speaker trails off before the end, but enough is said to recognise it.

List the words that are really part of the expression (*le*, *echando*, *ganas*), not the words inserted into it (*está*, *muchas*). Use the citation form, so every bent instance gets the same `form`.

Each expression has:

- **words:** the numbers of every word in it, including words split apart (*le está echando muchas ganas* → the numbers of *le*, *echando*, *ganas*). Never include words from the context lines.
- **form:** the citation form, so every instance of the same expression gets the same form:
  - verbs → infinitive, with *se* attached when pronominal: *me di cuenta* → *darse cuenta*;
  - clitics generalized: *se me olvidó* → *olvidársele*; *le echó ganas* → *echarle ganas*;
  - periphrases as patterns: *voy a ir* → *ir a + infinitivo*;
  - nouns and adjectives in base form: *unas bodas de chocolate* → *de chocolate*;
  - keep Mexican forms as they are; don't switch them to Spain's.
- **category:** one of:
  - `VID`: verbal idiom (*caer el veinte*, *echarle ganas*)
  - `LVC`: light-verb construction (*tomar una decisión*, *dar miedo*)
  - `VPC`: verb + particle with its own meaning
  - `IRV`: inherently reflexive verb or a reflexive use with a shifted meaning (*darse cuenta*, *irse*, *quedarse*)
  - `MVC`: verb periphrasis (*ir a + infinitivo*, *tener que + infinitivo*, *acabar de + infinitivo*)
  - `mexicanismo`: Mexican or Latin American slang expression (*no mames*, *a huevo*, *de chocolate*, *igual y*)
  - `marcador_discursivo`: discourse marker (*o sea*, *la neta*, *de hecho*, *sin embargo*)
  - `locucion`: adverbial or prepositional phrase (*a lo mejor*, *en vez de*, *lo de menos*)
  - `expresion_fija`: fixed phrase or formula (*ni modo*, *ya ni modo*, *qué onda*)
  - `colocacion`: transparent collocation, words that usually go together but mean what they say (*tomar café*, *hacer una pregunta*)
- **gloss:** the meaning here, in English, a few words.
- **mention:** `true` if the expression is being talked about rather than used.

### `grammar`: forms hard to follow at speed

List only these features: `past_subjunctive` (*si tuviera*), `pluperfect_subjunctive` (*si hubiera sabido*), `conditional_perfect` (*habría dicho*), `future_perfect` (*habrá llegado*), `clitic_cluster` (two clitics together: *se lo*, *me lo*, *dímelo*). Give the numbers of the words that carry the feature.

## Rules

- **Annotate every word** of the lines to annotate, once, with its exact number. Never annotate the context lines.
- **Don't correct the transcript.** If a word looks misheard, label what's written and add the flag `name` only if it really is a name.
- **The same expression gets the same `form`** every time it appears.
- **Return the JSON object only:** no commentary, no code fences.


## Senses already in the database

The words below already have senses in the database. For any word whose **lemma** is listed here, the `sense` field must be exactly one of:

- abono: null = basic meaning; S246 = installment payment, payment on account
- abusado: null = basic meaning; S59 = alert, careful, sharp
- acordeón: null = basic meaning; S139 = cheat sheet, crib notes
- acta: null = basic meaning; S108 = certificate, official record (acta de nacimiento)
- agarrado: null = basic meaning; S241 = stingy, tightfisted
- agarrar: null = basic meaning; S274 = catch (by the authorities)
- agua: null = basic meaning; S16 = watch out, careful (aguas)
- aguantar: null = basic meaning; S198 = wait, hold on, hang on
- aguinaldo: null = basic meaning; S145 = Christmas bonus, year-end bonus
- ahorita: null = basic meaning; S44 = later, in a bit, eventually; S45 = right now, just now
- andar: null = basic meaning; S196 = go out with, date (andar con)
- arreglar: null = basic meaning; S116 = get legal status, sort out papers
- asegurar: null = basic meaning; S273 = guarantee
- aventar: null = basic meaning; S39 = throw, toss; S40 = dare, go for it (aventarse)
- aventón: null = basic meaning; S97 = ride, lift
- aviador: null = basic meaning; S154 = no-show employee, ghost worker
- bajar: null = basic meaning; S205 = steal, take (someone's partner)
- banda: null = basic meaning; S194 = group of friends, crew, gang
- barbero: null = basic meaning; S156 = suck-up, brown-noser
- bestia: null = basic meaning; S280 = La Bestia (migrants' freight train)
- bien: null = basic meaning; S232 = very, really (bien bonito)
- bola: null = basic meaning; S42 = bunch, lot, crowd (una bola de); S43 = confused, mixed up (hacerse bolas)
- boleta: null = basic meaning; S142 = report card
- bolillo: null = basic meaning; S64 = bread roll, crusty roll; S65 = white person, gringo (slang)
- bolsa: null = basic meaning; S30 = handbag, purse; S31 = pocket
- botar: null = basic meaning; S181 = throw away, throw out, fire
- bravo: null = basic meaning; S180 = angry, mad, upset
- brincar: null = basic meaning; S122 = cross the border illegally, jump; S261 = cross over (a border)
- bronca: null = basic meaning; S8 = problem, trouble, hassle
- bueno: null = basic meaning; S49 = hello (answering the phone); S50 = well, okay, anyway (discourse)
- buey: null = basic meaning; S214 = dude, guy, idiot
- burro: null = basic meaning; S217 = ironing board
- buzo: null = basic meaning; S58 = alert, sharp, watchful
- bárbaro: null = basic meaning; S169 = great, terrific (Argentina)
- cabrón: null = basic meaning; S213 = dude, bastard, badass
- cachar: null = basic meaning; S182 = understand, get it, catch on (Chile); S183 = catch, catch red-handed
- caer: null = basic meaning; S20 = like someone, get along (caer bien)
- caja: null = basic meaning; S250 = checkout, cash register, till
- cajero: null = basic meaning; S251 = ATM, cash machine
- cajuela: null = basic meaning; S98 = car trunk, boot
- calentura: null = basic meaning; S244 = fever
- calificación: null = basic meaning; S135 = grade, mark
- camello: null = basic meaning; S157 = job, work (Colombia)
- camión: null = basic meaning; S9 = bus, city bus
- capaz: null = basic meaning; S230 = maybe, perhaps (capaz que)
- carnal: null = basic meaning; S33 = brother, buddy, bro
- carrera: null = basic meaning; S132 = degree program, major, career
- caseta: null = basic meaning; S92 = toll booth
- cañón: null = basic meaning; S240 = tough, hard, rough (está cañón)
- chiste: null = basic meaning; S54 = point, trick, the thing is
- chiva: null = basic meaning; S219 = belongings, stuff, things (chivas)
- chocar: null = basic meaning; S19 = annoy, irritate, can't stand
- choro: null = basic meaning; S209 = spiel, long-winded talk, BS
- chueco: null = basic meaning; S71 = illegal, crooked, dodgy
- chulo: null = basic meaning; S212 = cute, pretty, lovely
- chupar: null = basic meaning; S60 = drink alcohol, booze
- clavar: null = basic meaning; S203 = fall for, get hooked, obsess (clavarse)
- clave: null = basic meaning; S252 = PIN, password, code
- codo: null = basic meaning; S70 = stingy, cheap, tightfisted
- cofre: null = basic meaning; S99 = car hood, bonnet
- coger: null = basic meaning; S36 = have sex (vulgar)
- colectivo: null = basic meaning; S96 = shared minibus, shared taxi
- colonia: null = basic meaning; S106 = neighborhood, district
- comprobante: null = basic meaning; S112 = proof, proof of address, receipt
- concha: null = basic meaning; S63 = sweet bread roll, pan dulce
- constancia: null = basic meaning; S111 = certificate, proof, official statement
- contacto: null = basic meaning; S104 = power outlet, socket
- corralón: null = basic meaning; S78 = impound lot, car pound
- corriente: null = basic meaning; S234 = tacky, cheap, low-class
- coyote: null = basic meaning; S118 = people smuggler, border guide; S262 = people smuggler
- credencial: null = basic meaning; S109 = ID card, voter ID
- cruda: null = basic meaning; S11 = hangover
- crudo: null = basic meaning; S12 = hungover
- cuadra: null = basic meaning; S32 = city block
- cuero: null = basic meaning; S34 = attractive person, hottie
- cuota: null = basic meaning; S91 = toll, toll road
- currículo: null = basic meaning; S269 = résumé, track record
- dar: null = basic meaning; S227 = go ahead, OK, come on (dale)
- defensa: null = basic meaning; S100 = bumper (car)
- denuncia: null = basic meaning; S85 = police report, criminal complaint
- departamento: null = basic meaning; S105 = apartment, flat
- detenido: null = basic meaning; S86 = arrested, detainee
- echar: null = basic meaning; S197 = try hard, give it your all (echarle ganas)
- educado: null = basic meaning; S236 = polite, well-mannered
- efectivo: null = basic meaning; S245 = cash
- enganche: null = basic meaning; S247 = down payment, deposit
- esperar: null = basic meaning; S275 = hope
- este: null = basic meaning; S51 = um, uh (filler)
- extender: null = basic meaning; S282 = issue (a document)
- federal: null = basic meaning; S267 = federal police
- feria: null = basic meaning; S4 = money, cash (slang); S5 = small change, coins
- fiado: null = basic meaning; S249 = on credit, on tab
- ficha: null = basic meaning; S253 = deposit slip, payment slip, ticket
- fijar: null = basic meaning; S222 = guess what, listen (fíjate)
- firma: null = basic meaning; S114 = company, firm
- flaco: null = basic meaning; S22 = buddy, dude, honey (address)
- foco: null = basic meaning; S103 = light bulb
- folio: null = basic meaning; S110 = reference number, case number
- forro: null = basic meaning; S242 = attractive person, hottie
- foráneo: null = basic meaning; S188 = out-of-towner, out-of-state student
- fregar: null = basic meaning; S207 = bother, annoy, screw over
- fresa: null = basic meaning; S3 = posh, preppy, snobbish
- garita: null = basic meaning; S128 = border crossing, port of entry
- gato: null = basic meaning; S218 = hashtag, pound sign (#)
- giro: null = basic meaning; S126 = money order, wire transfer; S127 = line of business, type of business
- glorieta: null = basic meaning; S94 = roundabout, traffic circle
- gordo: null = basic meaning; S21 = dear, honey (term of endearment)
- grilla: null = basic meaning; S155 = office politics, politicking, scheming
- grueso: null = basic meaning; S239 = intense, heavy, serious (está grueso)
- grúa: null = basic meaning; S77 = tow truck
- guayabo: null = basic meaning; S163 = hangover (Colombia)
- guindar: null = basic meaning; S271 = hang on, cling to (a vehicle)
- hacer: null = basic meaning; S258 = pretend, play dumb (hacerse)
- halcón: null = basic meaning; S89 = lookout, cartel spotter
- harto: null = basic meaning; S179 = a lot, very, lots of
- hueso: null = basic meaning; S153 = government job, cushy post
- huevo: null = basic meaning; S68 = nerve, guts, balls (huevos)
- igual: null = basic meaning; S229 = maybe, anyway, still
- infracción: null = basic meaning; S76 = traffic ticket, fine
- ir: null = basic meaning; S195 = OK, deal, you're on (va)
- jalar: null = basic meaning; S25 = work, function, run; S26 = go along, join in, be up for; S264 = transport, smuggle (people)
- jarra: null = basic meaning; S62 = drunk (andar jarra)
- jefe: null = basic meaning; S15 = dad, mom (jefa), parents
- junta: null = basic meaning; S149 = meeting
- lado: null = basic meaning; S120 = the US, across the border (el otro lado)
- lana: null = basic meaning; S1 = money (slang), cash
- lata: null = basic meaning; S69 = nuisance, pain, bother (dar lata)
- levantar: null = basic meaning; S83 = kidnap, abduct; S84 = file, lodge (a report or complaint)
- licenciado: null = basic meaning; S134 = lawyer, college graduate (title)
- ligar: null = basic meaning; S202 = flirt, pick up, hook up
- liquidación: null = basic meaning; S147 = severance pay
- llanta: null = basic meaning; S95 = love handles, belly fat (llantas)
- llave: null = basic meaning; S101 = faucet, tap
- llegar: null = basic meaning; S201 = hit on, ask out (llegarle a alguien)
- luego: null = basic meaning; S46 = immediately, right away (luego luego)
- línea: null = basic meaning; S129 = the border, border line
- madre: null = basic meaning; S23 = thing, whatever, stuff (una madre)
- mamón: null = basic meaning; S35 = arrogant, stuck-up, jerk
- mandar: null = basic meaning; S18 = pardon?, sorry?, yes? (mande)
- manejar: null = basic meaning; S168 = drive (a car)
- mango: null = basic meaning; S171 = peso, money (Argentina); S172 = hunk, good-looking person (Mexico)
- manzana: null = basic meaning; S221 = city block
- materia: null = basic meaning; S133 = school subject, course
- medio: null = basic meaning; S231 = kind of, somewhat, rather; S281 = means
- mero: null = basic meaning; S47 = almost, nearly (ya mero); S48 = exactly, right, very (el mero día)
- mica: null = basic meaning; S124 = green card, laminated ID card
- migración: null = basic meaning; S268 = immigration authorities
- mina: null = basic meaning; S173 = girl, woman, chick (Argentina)
- mirar: null = basic meaning; S224 = look, listen, well (mira); S265 = see, realize; S277 = consider, look at (a matter)
- mojado: null = basic meaning; S117 = undocumented migrant (pejorative), wetback
- morbo: null = basic meaning; S284 = morbid curiosity
- mordida: null = basic meaning; S72 = bribe, kickback
- morro: null = basic meaning; S191 = kid, young guy, boy
- más: null = basic meaning; S279 = rather, instead
- nieve: null = basic meaning; S66 = ice cream, sorbet
- nomás: null = basic meaning; S52 = just, only, simply
- norte: null = basic meaning; S121 = the US, up north
- oficio: null = basic meaning; S150 = official letter, memo
- onda: null = basic meaning; S6 = vibe, atmosphere, feel; S7 = thing, deal, what's up (qué onda)
- operativo: null = basic meaning; S82 = police operation, raid, crackdown
- ordinario: null = basic meaning; S235 = vulgar, rude, coarse
- oso: null = basic meaning; S220 = embarrassment, cringe (qué oso)
- oír: null = basic meaning; S223 = hey, listen (oye)
- padre: null = basic meaning; S2 = cool, great, awesome
- palanca: null = basic meaning; S152 = connections, pull, influence
- paleta: null = basic meaning; S67 = popsicle, lollipop
- pana: null = basic meaning; S162 = buddy, friend (Venezuela)
- papel: null = basic meaning; S115 = immigration papers, legal status (papeles)
- parar: null = basic meaning; S41 = stand up, get up (pararse); S266 = pull over
- pasar: null = basic meaning; S38 = go too far, overdo it (pasarse); S272 = go through; S276 = happen
- pasta: null = basic meaning; S159 = money, dough (Spain)
- patrulla: null = basic meaning; S79 = police car, squad car
- pedo: null = basic meaning; S13 = drunk (vulgar); S14 = problem, issue, deal (vulgar)
- pegar: null = basic meaning; S206 = be a hit, catch on, be popular
- pena: null = basic meaning; S184 = embarrassment, shame, shyness (dar pena)
- pendejo: null = basic meaning; S175 = idiot, jerk, fool; S176 = kid, youngster (Argentina)
- permiso: null = basic meaning; S283 = permit
- perro: null = basic meaning; S215 = tough, hard, intense
- pesado: null = basic meaning; S238 = annoying, tiresome, unpleasant
- peso: null = basic meaning; S278 = peso (unit of money)
- pila: null = basic meaning; S28 = battery; S29 = energy, effort (echarle pila, ponerse las pilas)
- pileta: null = basic meaning; S167 = swimming pool (Argentina)
- pinche: null = basic meaning; S174 = damn, lousy, crappy
- pinta: null = basic meaning; S140 = skipping class, playing hooky (irse de pinta)
- piola: null = basic meaning; S170 = cool, nice, clever (Argentina)
- pirata: null = basic meaning; S208 = fake, knockoff, bootleg
- piso: null = basic meaning; S90 = extortion fee, protection money (cobro de piso)
- placa: null = basic meaning; S73 = licence plate, number plate; S74 = police badge
- planta: null = basic meaning; S148 = permanent, on staff (de planta)
- plata: null = basic meaning; S158 = money
- plaza: null = basic meaning; S87 = turf, cartel territory; S88 = job position, permanent post, tenure
- plebe: null = basic meaning; S192 = kids, young people, folks
- pluma: null = basic meaning; S10 = pen, ballpoint pen
- plática: null = basic meaning; S257 = talk, lecture, information session
- poco: null = basic meaning; S53 = really?, no way (a poco)
- pollera: null = basic meaning; S166 = skirt (Southern Cone)
- pollo: null = basic meaning; S119 = migrant being smuggled
- pomo: null = basic meaning; S61 = bottle of liquor
- pompa: null = basic meaning; S243 = butt, buttocks (pompas)
- preparatoria: null = basic meaning; S130 = high school, senior high
- prestación: null = basic meaning; S146 = job benefits, perks
- provocar: null = basic meaning; S178 = feel like, fancy, want
- pues: null = basic meaning; S228 = well, so, um (filler)
- puesto: null = basic meaning; S151 = stall, stand, street stall
- puro: null = basic meaning; S233 = only, nothing but, just
- quedar: null = basic meaning; S199 = agree, arrange, make plans (quedar en); S200 = fit, suit (clothes)
- quincena: null = basic meaning; S144 = paycheck, payday, biweekly pay
- radicar: null = basic meaning; S263 = live, reside
- rata: null = basic meaning; S216 = thief, crook
- raza: null = basic meaning; S193 = folks, people, the guys
- receta: null = basic meaning; S255 = prescription
- recibo: null = basic meaning; S107 = utility bill
- regadera: null = basic meaning; S102 = shower, shower head
- regalar: null = basic meaning; S177 = give me, can I have (¿me regala?)
- regio: null = basic meaning; S186 = great, terrific; S187 = person from Monterrey
- relajo: null = basic meaning; S210 = ruckus, fooling around, mess
- remesa: null = basic meaning; S125 = remittance, money sent home
- reprobar: null = basic meaning; S136 = fail (an exam or class)
- residencia: null = basic meaning; S123 = permanent residency, green card
- retén: null = basic meaning; S81 = checkpoint, roadblock
- rico: null = basic meaning; S185 = delicious, tasty, nice
- rifar: null = basic meaning; S24 = excel, rock, be great (rifarse)
- rollo: null = basic meaning; S55 = spiel, long story, talk; S56 = thing, matter, scene
- rumba: null = basic meaning; S161 = party, night out
- sacar: null = basic meaning; S260 = get out of, avoid, chicken out (sacarle)
- saco: null = basic meaning; S165 = jacket, blazer, sport coat
- salado: null = basic meaning; S237 = unlucky, jinxed
- salir: null = basic meaning; S17 = OK, deal, sounds good (sale)
- salón: null = basic meaning; S141 = classroom
- secundaria: null = basic meaning; S131 = middle school, junior high
- seguro: null = basic meaning; S254 = social security, public health clinic (el seguro)
- sobresalir: null = basic meaning; S285 = get ahead, do well
- suero: null = basic meaning; S256 = IV drip, rehydration drink
- sueño: null = basic meaning; S270 = sleepiness
- tanda: null = basic meaning; S248 = rotating savings club, savings circle
- tinto: null = basic meaning; S164 = black coffee (Colombia)
- tira: null = basic meaning; S75 = police, cops
- titular: null = basic meaning; S143 = graduate, get one's degree (titularse)
- tocar: null = basic meaning; S259 = have to, be one's turn (me toca)
- tomar: null = basic meaning; S37 = drink alcohol
- tope: null = basic meaning; S93 = speed bump
- torta: null = basic meaning; S27 = sandwich, sub
- tronar: null = basic meaning; S137 = fail, flunk (a class); S138 = break up, split up (a couple)
- trucha: null = basic meaning; S57 = alert, sharp, on the ball
- tránsito: null = basic meaning; S80 = traffic police, traffic cop
- vacilar: null = basic meaning; S211 = joke around, tease, have fun
- vaina: null = basic meaning; S160 = thing, stuff, matter (Caribbean)
- valer: null = basic meaning; S225 = OK, fine, all right (vale); S226 = not care, not matter (me vale)
- ventanilla: null = basic meaning; S113 = service window, counter
- viejo: null = basic meaning; S189 = dad, mom, parents (mis viejos); S190 = husband, wife, partner, girlfriend
- volar: null = basic meaning; S204 = steal, swipe, nick
