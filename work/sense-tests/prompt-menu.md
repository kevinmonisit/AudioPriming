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
- `null`, if the word is used in its basic meaning;
- one of the listed IDs (e.g. `"S12"`), if it's used in that meaning;
- `"new: lemma/meaning"`, only if none of the listed meanings fits.

Never reword a listed sense: pick its ID. Words whose lemma isn't listed get a sense as usual.

- acta: null = basic meaning; S1 = official certificate
- agarrar: null = basic meaning; S2 = catch (by the authorities)
- ahuevo: null = basic meaning; S3 = hell yeah
- asegurar: null = basic meaning; S4 = guarantee
- atorar: null = basic meaning; S5 = catch out, nab
- benito: null = basic meaning; S6 = 500-peso note
- bestia: null = basic meaning; S7 = La Bestia (migrants' freight train)
- brincar: null = basic meaning; S8 = cross over (a border)
- cagado: null = basic meaning; S9 = pissed off
- che: null = basic meaning; S10 = crappy (short for pinche)
- comprobante: null = basic meaning; S11 = proof document
- coyote: null = basic meaning; S12 = people smuggler
- currículo: null = basic meaning; S13 = résumé, track record
- dirección: null = basic meaning; S14 = address
- esperar: null = basic meaning; S15 = hope
- extender: null = basic meaning; S16 = issue (a document)
- federal: null = basic meaning; S17 = federal police
- folio: null = basic meaning; S18 = reference number
- forma: null = basic meaning; S19 = form (document)
- guindar: null = basic meaning; S20 = hang on, cling to (a vehicle)
- igual: null = basic meaning; S21 = maybe
- ine: null = basic meaning; S22 = voter ID card
- ir: null = basic meaning; S23 = okay (agreement)
- jalar: null = basic meaning; S24 = transport, smuggle (people)
- juzgado: null = basic meaning; S25 = court
- madre: null = basic meaning; S26 = thing
- mano: null = basic meaning; S27 = bro
- medio: null = basic meaning; S28 = means
- migración: null = basic meaning; S29 = immigration authorities
- mirar: null = basic meaning; S30 = consider, look at (a matter); S31 = see, realize
- molesto: null = basic meaning; S32 = annoyed
- morbo: null = basic meaning; S33 = morbid curiosity
- más: null = basic meaning; S34 = rather, instead
- operativo: null = basic meaning; S35 = police operation
- papel: null = basic meaning; S36 = documents, paperwork
- parar: null = basic meaning; S37 = pull over
- pasar: null = basic meaning; S38 = go through; S39 = happen
- permiso: null = basic meaning; S40 = permit
- pero: null = basic meaning; S41 = objection
- peso: null = basic meaning; S42 = peso (unit of money)
- pinche: null = basic meaning; S43 = damn
- radicar: null = basic meaning; S44 = live, reside
- retén: null = basic meaning; S45 = police checkpoint
- sacar: null = basic meaning; S46 = obtain (a document)
- secundaria: null = basic meaning; S47 = middle school
- sobresalir: null = basic meaning; S48 = get ahead, do well
- sueño: null = basic meaning; S49 = sleepiness
- total: null = basic meaning; S50 = so anyway
