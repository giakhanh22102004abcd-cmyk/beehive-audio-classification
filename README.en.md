# Nghe Tổ · Beehive audio classification

[Tiếng Việt](README.md) · English

**Which hive should be opened first?** *Nghe Tổ* ("listen to the hive") compares the sound of a hive over the last 24 hours with the sound the same hive made while it was known to be healthy. It then tells the beekeeper four things: which hive in which zone, what is suspected, why, and what to do.

| At a glance | In one sentence |
| --- | --- |
| **Goal** | Help a beekeeper open the hive that needs opening, instead of opening every hive in turn. |
| **Highlight** | Given one troubled hour and one calm hour of a hive it has never heard, the model ranks them correctly **81** times in 100. In another requeening round and on another farm it is **no better than guessing** (50). |
| **What it hears** | Queen problems only: a lost queen, or a new queen that the colony has not accepted yet. Brood diseases and mites have to be looked for by eye. |
| **Try it** | [The page](#try-it) runs entirely in the browser; no sound leaves the computer. On Windows a double click opens it. |
| **Check it** | [One command, 5 seconds](#check-it-yourself): every headline number is worked out again from the hourly scores. |
| **Not for** | Declaring a hive healthy, naming a disease, or replacing an inspection. |

**Only a minute and a half?** Download [the film](web/static/film/gioi-thieu.mp4?raw=true) (6 MB), in Vietnamese, with the real sound of a hive: from the microphone among the bees, to the message, to the open hive.

**Đặng Gia Khánh** · Team lead · Course project DPL302, FPT University Da Nang · Version 2.3.0, model 2.0.0

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/screenshots/trai-hom-nay.jpg">
  <img src="assets/screenshots/thung-ong-3d.webp" alt="Short film: a yard of hives in 3D with seven hives ringed in red. The hives are numbered in the order of the visit and the path is drawn on the grass. Hive 6 is opened: its sound at the moment of the reminder, the movements of opening a hive, the bottom of the cells where eggs should be, and the card that says what to do">
</picture>

*Lamps, sounds, dates and reasons are real, taken from 29 recordings of four hives. The hive, the combs, the recorder and the movements are illustrations. Hive 6 in the film is S4, the hive that the model hears best: S4 was flagged 4 hours after it lost its queen, S1 only after 48.*

The app, the documents and the labels in the figures are in Vietnamese. This page is a summary of them; a test checks that every number here also stands in the [Vietnamese README](README.md).

## In the yard

> **Goal:** look at the phone in the morning and know which zone to walk to, which hive to open, and what to do about what is found there.\
> **Highlight:** the lamp is only a reminder; opening the hive settles it. The beekeeper taps what was found, and the notebook counts how often the lamp was right in that very yard.

| Lamp | Meaning | What to do |
| --- | --- | --- |
| 🟢 Green | The hive still sounds as it did when healthy | No need to open it yet; keep the regular inspections |
| 🟡 Amber | It sounds somewhat different | Record for another 1–2 days |
| 🔴 Red | Suspected queen problem | Open it today or tomorrow: look for the queen, fresh eggs and queen cells |

- **The healthy sound, once.** Record it when the queen and fresh eggs have been seen, on a dry day, with engines and loudspeakers nearby switched off: one recording an hour, twelve in all. Every later day is compared with it, so a noisy one puts the lamp wrong for good. Three sample sounds on the page let the keeper hear whether a place is too loud.
- **A whole memory card at once.** The microphone sits inside the hive, the battery and the card in a box outside, so changing a card does not open the hive. The page reads folder and file names to learn which hive, zone and hour a recording belongs to.
- **The day before anything else.** When a beekeeper with a notebook opens the page, its first line says how many hives need opening, which ones and in which zone.
- **The reason next to the lamp.** The beekeeper can play two sounds of that very hive, one from when it was healthy and one from now.
- **The regular opening is counted too.** A green lamp does not replace it, so the page lists the hives that nobody has opened for longer than the beekeeper's own schedule, and adds them to the round after the red ones.
- **Honey, moves, splits and new queens are written down once for the whole yard.** The lamps then rest for a day, or stay dark until there is a new healthy sound, and the page calls when it is time to look. That new sound is begun with one button on the phone, at the hive in which the queen has just been seen; nobody copies a file.
- **Step by step.** Two gloved hands show the eight movements of opening a hive in 3D, followed by eight cards for what may be found, each with a picture to know it by and, where words leave a doubt, hands that show the work at a press. With gloves on, the phone reads each movement aloud. Beside every movement stands which signs after a sting mean calling an ambulance at once.
- **Messages on the phone.** A small computer in the yard can record all hives through its microphones, listen and write to the phone by itself: through ntfy, Telegram, or a bot of the keeper's own in Zalo, the messenger most of Vietnam already has. With ntfy the phone also hears of it when the station itself has been silent for 12 hours. This has not run in a real yard yet, nor with the real Zalo. A disk, a network or a power supply that fails halfway loses no message: tried through 100 storms of random faults.
- **Is it worth the money?** At 30,000 VND an hour, the labour saved in two years is worth 170,000 to 300,000 VND a hive. That is 56 to 98% of the four circuit boards of a [recorder built by hand](docs/may_ghi_tu_rap.md) (307,000 VND) and 7 to 13% of a bought one (2.3 million VND), so try one or two hives first.

## Goals and status

> **Goal:** build a monitor that a beekeeper can use, and say plainly how far it can be trusted.\
> **Highlight:** four of the seven goals are met and two are met in part. The hardest one, holding on another date and another farm, is **not met**.

| What it has to do | How it was measured | Result | Status |
| --- | --- | --- | --- |
| 1. Notice trouble in **a hive it never heard** | Train on three hives, score the fourth | AUROC **0.81** (0.70–0.91); median 0.76 over every choice of healthy hours | ● Met |
| 2. Hold when **the recorder changes** | Train on one recorder, score the other (two units of the same model) | 0.69 (0.56–0.82), but one of the four hives is ranked backwards | ◐ In part |
| 3. Hold on **another date and another farm** | Leave out a whole requeening round; take the unchanged model to Montréal | **0.59** (0.45–0.73) and **0.56** (0.45–0.73) | ○ Not met |
| 4. **Choose the model** without peeking at the scored hive | Compare 24 configurations with nested cross-validation | 0.77 with the choice included | ● Met |
| 5. Find out whether **sensors** help | Learn from temperature and humidity, score unseen hives | No: only 0.46, so they are not in the model | ● Met |
| 6. **Usable by a beekeeper** with nothing to install | Open the page and see which hive, why and how | It works, offline too; no real beekeeper has tried it yet | ◐ In part |
| 7. **Anyone can check** every number | One command recomputes them; retrain on another computer | Every number matches; only the step from raw audio has been run on our machine alone | ● Met |

*AUROC: take one troubled hour and one calm hour; how often does the model rank them correctly? 0.50 is guessing, 1.00 is always right. In rows 1 to 3, "met" means that the 95% interval lies above 0.50 and that the score follows the real dates of queen removal better than shifted dates.*

## How it works

> **Goal:** understand why the model sends a reminder or stays silent.\
> **Highlight:** comparing a hive with itself and then averaging over a day raises the AUROC on unseen hives from **0.60** to **0.81**.

![Three steps: listen to one minute of sound, subtract the baseline of the same hive, average over 24 hours and read the mean against two lines](reports/figures/three_steps.png)

1. **Listen.** Each minute of sound becomes 522 numbers that describe how the hum *fluctuates*. A logistic regression and a random forest together score the chance of trouble.
2. **Compare the hive with itself.** The baseline is subtracted: the mean score of the first 12 recorded hours, when the beekeeper knew that the hive was in order.
3. **Average over a day, then remind.** The hum changes between day and night, so the verdict rests on a mean over 24 hours and not on a single recording.

**What makes a lamp red?** When only the 300–600 Hz band is put back to its healthy state, **97** of 100 red hours turn off; with any other band it is **31** at most. The false red hours come from the same band (74 of 77). The reason shows what the model listens to; it does not prove that the queen is gone.

## Results

> **Goal:** know how much still holds when the model meets something it never heard.\
> **Highlight:** it works on unseen hives (**0.81**), is uncertain on an unseen recorder (**0.69**), and is no better than guessing in an unseen requeening round (**0.59**) and on an unseen farm (**0.56**).

![Four trials with their 95% intervals: unseen hives 0.81, unseen recorder 0.69, unseen requeening round 0.59, new farm 0.56](reports/figures/results.png)

- **Data.** First three rows: 4 hives in California, June and July 2022, 118 hours of audio, 1,184 scored hours of which 417 in trouble, **2 requeening rounds**. Last row: 3 hives in Montréal, 1,315 recordings. The 95% intervals resample whole days.
- **Why both 0.81 and 0.59?** In each round, two hives lost their queen on the same day. Leaving out one hive keeps the other hive of that day in the training part; leaving out both gives 0.59.
- **A healthy sound taken at another time.** 0.81 uses the first twelve hours of each hive. Over every choice of twelve healthy hours in a row the median is 0.76, and nine tenths of the choices lie between 0.64 and 0.84.
- **Is there a model with a higher score?** Yes, 0.84 on these four hives. On the new farm it drops to **0.47**, so it is not used.
- **Faults in the source data.** In 1,135 of 7,100 minutes a piece of 4.2 seconds repeats; without those minutes 0.81 becomes 0.78. Every recording opens with 0.4 seconds of switch-on noise.
- **Two levels.** Of 100 troubled hours the watch level (amber or red) catches **65**, and it wrongly flags **19** of 100 calm hours. The alarm level (red) catches 38 and wrongly flags 11.

## Limits

> **Goal:** use it where it fits.\
> **Highlight:** no reminder does not mean that the hive is healthy.

- **Few events.** Two requeening rounds in one place and two queen losses on another farm. A new model will only be considered after 5 more independent queen losses with known dates; so far there are 2.
- **Misses.** The watch level misses 35% of the troubled hours, the alarm level 62%.
- **An experiment, not an ordinary yard.** The author of the dataset removed the queens on purpose, and the hives were opened every day while the colony was getting used to the new queen. Part of the unusual sound may come from the opening. The oldest healthy sound in the data is 30 days old; how a hive compares after that, or in another season, has not been measured.
- **The lamp depends on when the healthy sound was recorded.** Two healthy sounds of the same hive, twelve recordings each, light different colours in 36 of 100 hours; with three recordings each, in 48. The lamp says which hive to open first; it does not replace opening it.
- **0.81 rests on an hour set by a person.** That a colony had accepted its new queen was judged from film, once a day. If the colonies really accepted a day later than logged, 0.81 becomes 0.76, and 0.63 when the model is fitted again; a day earlier changes nothing.
- **On an unheard recorder it is no better than one plain number.** One of 24 single numbers, chosen without looking at the hive being scored, reaches 0.67 at an unheard hive, less than the model, and 0.69 at an unheard recorder, the same as the model. Chosen after looking at all four hives, one number reaches 0.86: the extra is owed to the looking.
- **A colony that has left is only half measured.** When three recordings running are 10 dB softer than the hive's own healthy sound, a tenth of its power, the keeper is told that the hive has fallen nearly silent. On seven living colonies and 76 days of recordings this was never wrong. How many empty boxes it catches is unknown: there is no recording of one.
- **No lamp for the native bee.** The model has only heard *Apis mellifera*. *Apis cerana*, which many keepers in Vietnam have, is smaller and beats its wings 306 times a second, not 235. Raising the pitch of every recording by as much changes the lamp in 27 of 100 hours; the rule written beforehand allowed 10. So page and station light no lamp for a hive marked as native bees; the notebook, the calendar of inspections and the warning that a hive has fallen nearly silent stay.
- **It needs regular recordings.** A single minute reaches an AUROC of 0.64; going from 24 to 4 recordings a day lowers it from 0.81 to 0.66.
- **Not tried in the field.** No real beekeeper has used it, our [low-cost recorder](docs/may_ghi_tu_rap.md) has only run on a simulated board, and no veterinarian has reviewed the part on diseases. The tools for a fair trial, with rules written beforehand, are [ready](docs/thu_o_trai.md).

**What misleads the lamp, and what does not.** One thing at a time was changed in the recordings of the same four hives, and the lamp of every hour was read again. The rules allowed 10 hours in 100. Rain, wind, propolis, engines, traffic, voices, other microphones and the native bee were made by computer; there is no real recording of any of them yet. The model cannot tell by itself that rain, an engine or a sealed microphone has misled it.

| Changed | Hours in 100 with a wrong lamp | What the keeper does |
| --- | ---: | --- |
| MP3 or M4A files from 128 kbit/s | 5 | Fine to use |
| A new microphone of the same kind, in the same place | 7 | Fine to use |
| A recorder that sets its own volume | 9 | Fine to use |
| Starting a few seconds earlier or later, 5 minutes an hour | 10 | Fine to use |
| Six hours of strong wind | 16 | Wait for 24 calm hours |
| Starting a few seconds earlier or later, 1 minute an hour | 18 | Record 5 minutes an hour |
| A microphone that misses the low notes, or hisses | 20 | Buy one whose range begins low enough, such as the INMP441 |
| Six hours without a recording | 23 | Wait for a full day of recordings |
| Changing to another kind of microphone halfway | 23 | Record the healthy sound again |
| Six hours of an engine, passing motorbikes or a loudspeaker beside the hive | 27 | Move it away, wait for 24 quiet hours |
| A hum as high as that of the native bee | 27 | Mark the hive as native bees: no lamp then |
| Changing to MP3 files at 32 kbit/s halfway | 32 | Keep to one kind of file, WAV at best |
| The healthy sound recorded in heavy rain | 40 | Record it on a dry day |
| Propolis: 1 hole in 20 left in the microphone's mesh | 47 | Scrape the mesh at every inspection |
| Six hours of heavy rain | 53 | Wait for 24 dry hours; in weeks of rain, open on schedule |
| Beside a road that is never quiet | 56 | No recorder there |
| The healthy sound recorded while an engine is running | 74 | Switch the engine off first |

## Try it

> **Goal:** listen, look, and add a recording of your own.\
> **Highlight:** on Windows a double click opens it, with nothing to install. Elsewhere Python 3.8 or later is enough.

**Windows:** [download the repository](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/archive/refs/heads/main.zip) (58 MB), unzip it and double-click `mo-trang.cmd`. Elsewhere, or from a terminal:

```bash
git clone https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification.git
cd beehive-audio-classification
python -m http.server 8000 --bind 127.0.0.1 --directory web/static
```

Open [127.0.0.1:8000](http://127.0.0.1:8000/). An example yard built from 29 real recordings is already there. With no recordings of your own, press *Trại của tôi*, then **Mượn trại thử**: twelve hives with real scores, moved to today, in which every button may be pressed and which one press clears away. Your own recordings are analysed in the browser, with the same verdict as the Python version. WAV files of five minutes every hour are the safest choice.

## Check it yourself

> **Goal:** nobody has to take our word for it.\
> **Highlight:** retraining on another computer gave exactly the published numbers.

| To check | Command | Needs | Time |
| --- | --- | --- | --- |
| The numbers on this page | `python scripts/check_report.py` | Python 3.8 or later, nothing else | about 5 seconds |
| The first three trials, trained again | `python scripts/check_training.py` | `requirements.txt` | about 3 minutes |
| Why a lamp is red | `python scripts/10_why.py` | `requirements.txt` | about 2 minutes |
| Browser and Python agree; documents match the tables | `python -m pytest` | `requirements.txt`, Node | about 2 minutes |
| The whole way from microphone to message, no hardware needed | `python scripts/thu_tron_duong.py` | `requirements-tram.txt` (71 MB, no torch) | about 1 minute |

Install once: `pip install -r requirements.txt`, Python 3.11. On Linux without an NVIDIA card, run the line at the top of [`requirements.txt`](requirements.txt) first; without it pip also fetches the NVIDIA libraries and takes 5.6 GB of disk.

## Read more

> **Goal:** one page for each question.\
> **Highlight:** start with the critical questions if you want to find the weak points.

| To learn | Open (in Vietnamese) |
| --- | --- |
| 44 hard questions, answered with numbers | [Critical questions](docs/phan_bien.md) |
| What the model learned, when to use it and when not | [Model card](models/nghe_to/README.md) |
| 62 experiments, including those that failed | [Training log](reports/nhat_ky_huan_luyen.md) |
| How it compares with published results | [Published results](reports/chung_cat/moc_cong_bo.md) |
| Which question each table and figure answers | [Index of the reports](reports/README.md) |
| How to run it, watch it and start again from raw audio | [Operations](docs/quan_ly_van_hanh.md) |
| How to place the microphone, read the lamps and open a hive | [Guide for beekeepers](docs/huong_dan_nguoi_nuoi.md) |
| How one small computer listens to a whole yard; on Windows, double-click `mo-tram.cmd` and answer three questions | [Yard station](docs/tram_o_trai.md) |
| How to build a low-cost recorder: parts, wiring, program | [Recorder you can build](docs/may_ghi_tu_rap.md) |

## Data and licences

> **Goal:** reuse it within the terms.\
> **Highlight:** code, model and documents are under the MIT licence; each dataset keeps its own.

| Dataset | Used for | Licence |
| --- | --- | --- |
| [Smart Bee Colony Monitor](https://www.kaggle.com/datasets/annajyang/beehive-sounds), Anna Yang | Training, testing, the example recordings of the page | CC0 1.0 |
| [NU-Hive](https://doi.org/10.5281/zenodo.1321278), Nolasco and Benetos | Only to tell whether bees can be heard at all | CC BY 4.0 |
| [UrBAN](https://doi.org/10.20383/103.0972), Abdollahi et al. | Only to score the model on a new farm | CC BY 4.0 |
| [Bulić 2026](https://github.com/bulicp/beehive_dataset) | Only for comparison; not used for training, not redistributed | None stated |
| [Bee Together](https://www.mdpi.com/1424-8220/24/18/6067), Bricout et al. | Only in an experiment, not in the released model | Not verified |

Terms and credits of each part: [NOTICE.md](NOTICE.md). How to cite the project: [CITATION.cff](CITATION.cff). Licence text: [LICENSE](LICENSE).
