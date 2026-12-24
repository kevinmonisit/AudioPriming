# Card-writing test brief

You are writing Anki cards for a learner of Mexican/Latin American Spanish (about B1). Each card is one real audio clip containing exactly one new word or expression (the *nugget*). Code has already chosen up to two candidate clips per nugget. For each nugget, do the job below. Use only what's in this file: no web, no other files.

## Your job, per nugget

1. **Choose** the candidate (A or B) where a learner hearing only that clip could best guess what the nugget means, or **reject** both with a short reason (e.g. only makes sense with the story; meaning can't be guessed; the nugget is being talked about rather than used).
2. **Mishearing check:** if a word in the chosen clip looks like a transcription error, say which and what was probably said; otherwise null.
3. **meaning:** the nugget's meaning *in this context*, one line in English, at most 12 words.
4. **explanation:** 1–3 sentences in English: what it means here, how it's used, any nuance (e.g. Mexican vs general Spanish). Don't invent; if unsure, say so and lower your confidence. 'Mentions' (the hosts discussing the word) are given as extra evidence only.
5. **register:** one of neutral / informal / vulgar / regional (add the region when regional, e.g. 'regional: Mexico').
6. **gloss:** each candidate comes with an existing English gloss (written for another purpose). Keep it unless it gets the nugget wrong; if so, give a corrected gloss, else null.
7. **confidence:** high / medium / low in your meaning.

## Output

Write a JSON array to the output file you were given, one object per nugget, in order:
```json
{"id": 1, "nugget": "...", "choice": "A" | "B" | "reject", "reason": "...", "mishearing": null, "meaning": "...", "explanation": "...", "register": "...", "gloss_fix": null, "confidence": "high"}
```
When rejecting, still fill meaning/explanation/register (they're useful for a later card).

## Sources

- **L**: Mextalki podcast, 'La Prisión Lecumberri' (two Mexican hosts chatting over beers; a Spanish-teaching show). Summary: Over beers, Efra tells Diego how he and his fiancée Isa tried to register their marriage at a Mexican civil-registry court, and the paperwork runaround that followed. Along the way: Mexican slang like "ciscado", "de chocolate" and "en fachas", a rant about tipping, and a thank-you to a listener. Strong language throughout.
- **R**: Radio Ambulante, 'Antología centroamericana' (narrated documentary with interviews; Central American migrants and smugglers). Summary: Radio Ambulante revisits three of its early stories from Central America. A man who earns his living guiding migrants north explains his route to the US border; a friend of the singer Facundo Cabral recalls the night their car was attacked in Guatemala City; and Manuel Zelaya, then president of Honduras, tells how he was suddenly flown out of his own country.

## Nuggets

### 1. la neta  (source L)

**Candidate A**
- line before: (1) Hoy fuimos de regreso al juzgado
- **clip:** (1) y antes de esto mi papá me dijo: "La neta, (1) yo creo que quiere dinero.
- line after: (1) Dile: Oye, y para ya la cita, ya para casarnos, ¿cuánto quieres?".
- existing gloss: And before this my dad told me, "Honestly, I think they want money.

### 2. cagado (estar cagado)  (source L)

**Candidate A**
- line before: (1) Estoy muy molesto con esas personas.
- **clip:** (1) Estoy cagado con el sistema, ¿no?
- line after: (1) Y mi papá tenía razón, te voy a decir por qué.
- existing gloss: I'm pissed as shit at the system, right?

**Candidate B**
- line before: (0) Eh, muy molesto. Muy molesto.
- **clip:** (1) Estoy muy molesto con esas personas. (1) Estoy cagado con el sistema, ¿no?
- line after: (1) Y mi papá tenía razón, te voy a decir por qué.
- existing gloss: I'm really annoyed with those people. I'm pissed as shit at the system, right?

**Mention** (hosts discussing the word): (1) Estoy cagado con esas personas. ¿Entiendes cagado? (0) Eh, muy molesto. Muy molesto.

### 3. a huevo  (source L)

**Candidate A**
- line before: (1) Llego y me dice: "Necesito el folio de tu cita".
- **clip:** (1) A huevo. Yo sabía que la tenía que imprimir.
- line after: (1) Hasta que cuando agendas tu cita, imprímela, mano,
- existing gloss: Damn right. I knew I had to print it.

### 4. atorar  (source L)

**Candidate A**
- line before: (0) Ahí me atraparon, ahí encontraron mi punto débil, ¿no?
- **clip:** (0) Ahí- Ándale ...encontraron mi punto débil, ahí me atoraron.
- line after: (1) Sí. Mhm. Y se usa mucho con los policías, ¿no?
- existing gloss: There- Exactly ...they found my weak spot, that's where they got me.

**Candidate B**
- line before: (1) Sí. Mhm. Y se usa mucho con los policías, ¿no?
- **clip:** (1) Como: "Ah, fue en esa avenida donde me atoró un policía".
- line after: (0) Sí, o sea, porque quizás hiciste ahí,
- existing gloss: Like, "Ah, it was on that avenue where a cop got me."

### 5. de chocolate  (source L)

**Candidate A**
- line before: (0) Son de chocolate.
- **clip:** (1) Son falsas, son, eh, son simbólicas, son de chocolate.
- line after: (1) De hecho, creo que, por ejemplo, esta es una boda simbólica.
- existing gloss: They're fake, they're, uh, symbolic, they're chocolate.

**Candidate B**
- line before: (1) Suena bien español formal y estándar.
- **clip:** (1) Ajá. Un mexicano diría: "Esta es una boda de chocolate".
- line after: (0) De chocolate, mano, sí, sí, sí.
- existing gloss: Uh-huh. A Mexican would say, "This is a chocolate wedding."

**Mention** (hosts discussing the word): (0) o si también son como de puro, de, de chocolate, mano. (0) ¿A qué se refiere esa expresión, güey? (0) Son de chocolate.

### 6. ciscado  (source L)

**Candidate A**
- line before: (1) pretende o finge dar un golpe y el otro como: “No, no, no”.
- **clip:** (1) Ah, está ciscado, ¿verdad?
- line after: (0) Ah, okey, exacto, exacto. Estás como traumado, ¿no? Sí.
- existing gloss: Ah, he's spooked, right?

**Candidate B**
- line before: (0) Sí, sí, sí, sí. Por cualquier cosa, sí,
- **clip:** (0) ya estamos, ya estamos ciscados, mano. Ciscados.
- line after: (1) Ándale. Mhm.
- existing gloss: we're already, we're already spooked, man. Spooked.

**Mention** (hosts discussing the word): (0) Ciscados. Estamos, eh, como, ¿cómo podrías definir ciscado? (0) Es como: estoy prevenido (0) porque alguna vez me, tuve una mala situación (0) y por eso ahora prevengo las cosas, ¿no? Es: estoy ciscado. (1) Creo que también es un sinónimo mexicano para decir traumado. (0) Traumado, sí, exacto. Entonces, por eso el, el decir estoy ciscado (0) es como prevengo, prevengo una situación. Mhm.

### 7. en fachas  (source L)

**Candidate A**
- line before: (1) "Ah, no ma'. Ah, ¿nos va a casar de una vez o qué, qué, qué es esto?", ¿no?
- **clip:** (0) Y tú así de: "Y yo en estas fachas, güey", ¿no? [risa]
- line after: (1) Y yo así con: "Bueno, mano.
- existing gloss: And you're like, "And me looking like a slob, dude," right?

**Candidate B**
- line before: (1) Y yo así con: "Bueno, mano.
- **clip:** (1) Mano, yo traigo el de Galatasaray, no son fachas tampoco". [risa]
- line after: (0) Mano, ¿a qué, a qué, a qué se refiere esa palabra, mano?
- existing gloss: Bro, I'm wearing my Galatasaray one, it's not slob clothes either."

**Mention** (hosts discussing the word): (0) Mano, ¿a qué, a qué, a qué se refiere esa palabra, mano? (0) Fachas, en fachas (1) Ahm, [chasquido de lengua] fachas es como sloppy clothing. (0) Como algo sin esfuerzo, como ropa sin esfuerzo.

### 8. periplo  (source R)

**Candidate A**
- line before: (3) Chiapas. De Chiapas para Veracruz.
- **clip:** (2) Y este periplo que describe es su ruta de trabajo.
- line after: (3) Y Monterrey, la frontera.
- existing gloss: And this journey he's describing is his work route.

### 9. coyote  (source R)

**Candidate A**
- line before: (2) Y solemos hablar del migrante,
- **clip:** (2) pero no tanto del guía al que se le conoce como coyote, (2) el que vive de cruzar inmigrantes por las fronteras
- line after: (2) en su ruta al país norteamericano.
- existing gloss: but not so much about the guide known as a coyote, the one who makes a living taking immigrants across the borders

### 10. dizque  (source R)

**Candidate A**
- line before: (3) O mucha gente, pues no llega.
- **clip:** (3) Las mismas autoridades dizque te siguen porque eres coyote,
- line after: (3) pero la realidad de las cosas
- existing gloss: The authorities themselves supposedly go after you because you're a coyote,

### 11. guindado  (source R)

**Candidate A**
- line before: (3) Si eres un mal coyote, llevas aguantando hambre a la gente,
- **clip:** (3) aguantando sueño, guindado en un tren, caminando días y noches.
- line after: (3) Cuestión que pasan coyotes.
- existing gloss: going without sleep, hanging off a train, walking days and nights.

**Candidate B**
- line before: (3) que ya no lleva un peso para pagarlo.
- **clip:** (3) Más le toca ir guindado en la bestia (3) aguantando frío, sol, hambre, sueño.
- line after: (3) Corres el riesgo que te cortes un pie, que te caigas del tren,
- existing gloss: He has to go hanging off the Beast enduring cold, sun, hunger, sleeplessness.

### 12. lo de menos  (source R)

**Candidate A**
- line before: (3) te meten en un tráiler cuarenta, cincuenta, sesenta.
- **clip:** (3) Para ellos es lo de menos.
- line after: (3) Y a parar a la frontera.
- existing gloss: For them it doesn't matter.

**Candidate B**
- line before: (3) que llegan a Tapachula, contratan un tráiler,
- **clip:** (3) te meten en un tráiler cuarenta, cincuenta, sesenta. (3) Para ellos es lo de menos.
- line after: (3) Y a parar a la frontera.
- existing gloss: and stuff forty, fifty, sixty into a truck. For them it doesn't matter.

### 13. desgarbado  (source R)

**Candidate A**
- line before: (8) y Facundo recién arrancaba su carrera artística
- **clip:** (7) Era un hombre desgarbado,
- line after: (7) además con un atractivo impresionante
- existing gloss: He was a lanky, gangly man,

**Candidate B**
- line before: (8) y Facundo recién arrancaba su carrera artística
- **clip:** (7) Era un hombre desgarbado, (7) además con un atractivo impresionante
- line after: (7) para hacia las, hacia las mujeres.
- existing gloss: He was a lanky, gangly man, and on top of that, with an incredible appeal
