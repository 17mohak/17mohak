<img src="assets/mohak.svg" width="100%" alt="MOHAK in huge letters, each filled with moving material from one project: GPT-2 predictions, football valuation gaps, an insurance policy with its exclusions highlighted, a song's waveform, and a gene with a deletion marked in red.">

# I build things that show their working

I'm Mohak. I like taking something opaque and opening it up until you can see why it does what it does. Each letter up there is a window into one of these.

<br>

<a href="https://github.com/17mohak/synapse"><img src="assets/m.svg" width="150" align="left" alt="The letter M, filled with GPT-2's predictions racing through its layers"></a>

### [Synapse](https://github.com/17mohak/synapse)

**Watch GPT-2 make up its mind.** Synapse reads the model's best guess at each of its 12 layers, so you see an answer form, and see when it never really knew. "Water is made of hydrogen and" gets oxygen, 29 points clear. The Eiffel Tower gets London, by a whisker.

<sub>TypeScript, D3, FastAPI, TransformerLens</sub>

<br clear="left">
<br>

<a href="https://github.com/17mohak/fairvalue"><img src="assets/o.svg" width="150" align="left" alt="The letter O, drawn as a football pitch with a valuation gap for each of 14 leagues"></a>

### [FairValue](https://github.com/17mohak/fairvalue)

**Price the player, then audit the price.** It values 5,820 footballers without ever seeing nationality, then checks who it gets wrong. The market prices non-UEFA players about 10% higher than the model expects, relative to UEFA players. The starting hypothesis was the opposite.

<sub>Python, FastAPI, Next.js. <a href="https://fairvalue.web.app">Try it live</a></sub>

<br clear="left">
<br>

<a href="https://github.com/17mohak/the-fine-print"><img src="assets/h.svg" width="150" align="left" alt="The letter H, filled with insurance policy text, its exclusions highlighted in pink"></a>

### [The Fine Print](https://github.com/17mohak/the-fine-print)

**Find the clause that costs you.** Give it an Indian health insurance policy and it marks the waiting periods, limits and exclusions, each tied to its exact words. If a quote can't be found in the document, the finding is thrown out. Early days: tested on specimen policies so far.

<sub>Java, Spring Boot, PDFBox. <a href="https://thefineprint.web.app">Try it live</a></sub>

<br clear="left">
<br>

<a href="https://github.com/17mohak/strata"><img src="assets/a.svg" width="150" align="left" alt="The letter A, filled with layers of a moving waveform"></a>

### [Strata](https://github.com/17mohak/strata)

**An X-ray for songs.** Upload a track and see its sections, key, chords and emotional arc, plus where the drop lands. Then it boils the song down to 73 numbers and finds its closest relatives.

<sub>Python, librosa, music21, FAISS, Next.js</sub>

<br clear="left">
<br>

<a href="https://github.com/17mohak/biosync"><img src="assets/k.svg" width="150" align="left" alt="The letter K, filled with DNA bases, three of them lit in red"></a>

### [BioSync](https://github.com/17mohak/biosync)

**Line up two genes and see what changed.** It pulls real sequences from GenBank, aligns them and lights up the mutations. The red bases in the K are the ones lost in the most common cystic fibrosis mutation. The five coloured codons spell MOHAK in amino acids, but human cells read the O as "stop" and give up after the M.

<sub>Python, FastAPI, Next.js, Canvas. <a href="https://biosync-gd6f.vercel.app">Try it live</a></sub>

<br clear="left">
<br>

### Can you read GPT-2's mind?

There's a new sentence every day. Pick the word you think GPT-2 rates highest, not the word that's right. Your click opens a GitHub issue that's already filled in. Submit it and the answer turns up there.

<img src="https://raw.githubusercontent.com/17mohak/17mohak/live/round.svg" width="100%" alt="Today's unfinished sentence. The text version is linked below.">

<a href="https://github.com/17mohak/17mohak/issues/new?title=gpt2%3A+A&body=Submit+this+and+the+answer+will+show+up+below+shortly."><img src="https://raw.githubusercontent.com/17mohak/17mohak/live/a.svg" width="415" alt="Guess option A"></a> <a href="https://github.com/17mohak/17mohak/issues/new?title=gpt2%3A+B&body=Submit+this+and+the+answer+will+show+up+below+shortly."><img src="https://raw.githubusercontent.com/17mohak/17mohak/live/b.svg" width="415" alt="Guess option B"></a> <a href="https://github.com/17mohak/17mohak/issues/new?title=gpt2%3A+C&body=Submit+this+and+the+answer+will+show+up+below+shortly."><img src="https://raw.githubusercontent.com/17mohak/17mohak/live/c.svg" width="415" alt="Guess option C"></a> <a href="https://github.com/17mohak/17mohak/issues/new?title=gpt2%3A+D&body=Submit+this+and+the+answer+will+show+up+below+shortly."><img src="https://raw.githubusercontent.com/17mohak/17mohak/live/d.svg" width="415" alt="Guess option D"></a>

<img src="https://raw.githubusercontent.com/17mohak/17mohak/live/answer.svg" width="415" alt="The last sentence, with GPT-2's odds for each word"> <img src="https://raw.githubusercontent.com/17mohak/17mohak/live/players.svg" width="415" alt="The visitors who have read GPT-2's mind most often">

<sub>Can't see the pictures? <a href="https://github.com/17mohak/17mohak/blob/live/round.md">Play the text version</a>.</sub>

<br>

### My year, as rock

<img src="https://raw.githubusercontent.com/17mohak/17mohak/live/year.svg" width="100%" alt="A cross-section of rock layers built from the last year of GitHub contributions">

Each layer is a week, with the oldest at the bottom. Each speck is one contribution, and the dark seams are quiet weeks. The fossils are the letters from the top, buried in the week I created that repo.

<br>

### More to poke at

- **[VaaniSetu](https://github.com/17mohak/vaanisetu)**: photograph a prescription, bill or notice and hear it explained in one of seven languages.
- **[Virtual try-on](https://github.com/17mohak/gemini-jewelry-virtual-tryon)**: try on jewellery and clothes, with the rest of your photo restored from the original pixels.
- **[RentLens](https://github.com/17mohak/mumbai-rent-mispricing)**, with [jatinli](https://github.com/jatinli): which Mumbai flats are overpriced? Across 573 listings, Mulund rents sat about 23.5% below fundamentals.

<details>
<summary>What the letters are made of</summary>
<br>

- **M**: real GPT-2 small predictions for six prompts, one per ridge. Amber is the token that wins at the last layer.
- **O**: 14 European leagues. The longer the lane, the further the market sits above the model for non-UEFA players.
- **H**: the sample policy that ships with The Fine Print. The insurer is invented.
- **A**: the only one that's made up. It's a drawing of a song, not a recording.
- **K**: part of the human CFTR gene, from NCBI record NM_000492.4, with `ATG TAG CAT GCT AAA` written over it. The O is pyrrolysine, an amino acid only some microbes use.

The letters are plain SVG drawn by [`build.py`](build.py). The game and the rock are redrawn by [a GitHub Action](.github/workflows/live.yml).

</details>
