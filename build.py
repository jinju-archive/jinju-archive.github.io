# Builds the Jinju Archive sources site (GitHub Pages): index.html + one folder per episode.
# Episode data lives in this file; Commons licence data comes from <ep>_commons.json (fetched from the Commons API).
import html, json, os, urllib.parse
E = html.escape
CSS = """:root{--ink:#13101f;--text:#1a1726;--muted:#5b6070;--line:#e4e1ee;--accent:#4a3aa0;--amber:#f5a524;--bg:#fff}
@media (prefers-color-scheme:dark){:root{--text:#ece9f5;--muted:#a7a3b8;--line:#2e2a40;--accent:#b7adf2;--bg:#13101f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 -apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif}
header{background:var(--ink);color:#fff;padding:40px 16px 32px}header .w,main{max-width:960px;margin:0 auto}
.k{color:var(--amber);font-size:13px;font-weight:700;letter-spacing:.2em}h1{margin:6px 0 4px;font-size:30px}header p{margin:0;color:#c9c2ee}
main{padding:24px 16px 64px}h2{font-size:20px;margin:36px 0 8px}p.note{color:var(--muted);margin:0 0 12px}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-weight:600}a{color:var(--accent)}td.f{word-break:break-word}
@media (max-width:640px){table,tbody,tr,td{display:block}thead{display:none}tr{border-bottom:1px solid var(--line);padding:8px 0}td{border:0;padding:2px 0}}
ul{padding-left:20px}li{margin:4px 0}footer{color:var(--muted);font-size:13px;margin-top:48px}"""

def page(title, kicker, sub, body):
    return (f'<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(title)}</title><style>{CSS}</style><header><div class="w"><div class="k">{E(kicker)}</div><h1>{E(title)}</h1><p>{E(sub)}</p></div></header>'
            f'<main>{body}<footer>Jinju Archive · 진주 아카이브. Corrections and takedown requests: please leave a comment on the video.</footer></main></html>')

GSK = {
  'slug': 'golden-state-killer', 'no': '001', 'title': 'The Golden State Killer', 'ko': '골든 스테이트 킬러',
  'commons': 'gsk_commons.json',
  'what': {  # what each file shows, in the video
    'Visalia Ransacker.jpg': 'Visalia Ransacker composite sketch (1975)', 'Joseph James DeAngelo.jpg': 'Joseph DeAngelo, Exeter police photo (1973)',
    'Joseph DeAngelo mugshot.jpg': 'Booking photo (2018)', 'ONS composites.jpg': 'Original Night Stalker composites',
    'EAR-ONS-Punishment map.png': 'Hand-drawn "Punishment" map attributed to the offender', 'EAR-ONS-Mad is the Word Front.jpg': '"Mad is the Word" handwritten poem attributed to the offender',
    'EAR-ONS Maggiore Suspects 1978.jpg': '1978 suspect flyer, Maggiore case', 'Home Ransacked by the East Area Rapist.jpg': 'Ransacked victim home',
    'Ski Masks Worn by East Area Rapist.jpg': 'Ski masks', 'Shoelace as Evidence in the East Area Rapist Case.jpg': 'Shoelace evidence, Maggiore case',
    'Keeping Tabs on the Case.jpg': 'Case records', 'Rapist Turns to Murder.jpg': 'FBI case material', 'Evidence (East Area Rapist).jpg': 'Evidence',
    'The Evidence Room.jpg': 'Evidence room', 'Golden State Killer police sketch vs mugshot.png': 'Composite sketch beside the 2018 booking photo',
    'Location of Some Escapes by the East Area Rapist.jpg': 'Escape routes map', 'East Area Rapist Attacks Map.jpg': 'Attacks map',
    'East Area Rapist Press Conference 2018 04 25.webm': '2018 arrest press conference (video)', 'Clues Sought in Unsolved East Area Rapist Case.webm': 'FBI 2016 appeal for tips (video)',
    'P v DeAngelo Redacted Search Warrant Final.pdf': 'Redacted search warrant affidavit', 'Sketch of the East Area Rapist Suspect.jpg': 'East Area Rapist composite sketch',
  },
  'fill': {  # Commons pages with no machine-readable licence
    'EAR-ONS-Punishment map.png': ('Public domain (per Commons)', 'Sacramento Police Department', 'File:EAR-ONS-Back of "Punishment" map.png'),
    'EAR-ONS-Mad is the Word Front.jpg': ('Public domain (per Commons)', 'Sacramento Police Department', 'File:EAR-ONS-"Mad is the Word" Front.jpg'),
  },
  'other': [
    ('Katie and Brian Maggiore', 'FBI, public domain (U.S. federal government work)', 'https://www.fbi.gov/image-repository/katie_brian_maggiore.jpg/view'),
    ('Paul Holes at CrimeCon 2019', 'Photo by Michelle Callahan, CC BY 2.0', 'https://commons.wikimedia.org/wiki/File:Paul_Holes_-_at_Crime_Con_2019_New_Orleans.jpg'),
  ],
  'facts': [
    ('Ventura County District Attorney, joint release on sentencing (2020-08-21)', 'https://da.venturacounty.gov/2020/08/august-21-2020'),
    ('Orange County District Attorney, charges media advisory', 'https://ocdistrictattorney.gov/?p=24339'),
    ('Fox LA: pleads guilty to 13 murders, including 4 OC slayings', 'https://www.foxla.com/news/golden-state-killer-pleads-guilty-to-13-murders-including-4-oc-slayings'),
    ('ABC30: Visalia detective came face to face with serial killer in 1975', 'https://abc30.com/post/visalia-detective-came-face-to-face-with-serial-killer-in-1975/3393359/'),
    ('TheWrap: Was the Golden State Killer also the Visalia Ransacker?', 'https://www.thewrap.com/ill-be-gone-in-the-dark-state-killer-visalia-ransacker/'),
    ('Sun-Gazette: former Exeter officer charged with the 1975 murder of Claude Snelling', 'https://thesungazette.com/article/news/2018/08/15/former-exeter-police-officer-joseph-james-deangelo-jr-charged-with-the-1975-murder-of-claude-snelling-in-visalia'),
    ('CBS13: Who is Joseph DeAngelo?', 'https://www.cbsnews.com/sacramento/news/who-is-joseph-deangelo/'),
    ('WRAL/AP archive', 'https://www.wral.com/archive/17513400/'),
    ('NBC Bay Area/AP: victims voice relief after arrest', 'https://www.nbcbayarea.com/news/local/victims-voice-relief-after-arrest-in-golden-state-killer-case/2031280/'),
    ('ABC10: honoring the homicide victims', 'https://abc10.com/article/news/local/honoring-the-golden-state-killer-homicide-victims/103-546280255'),
    ('CBS SF / FBI renews efforts (2016)', 'https://www.cbsnews.com/sanfrancisco/news/fbi-renews-efforts-to-track-down-infamous-serial-killer/'),
    ('NPR: Paul Holes interview (2023)', 'https://www.npr.org/2023/10/06/1203897830/after-a-career-of-cracking-cold-cases-investigator-paul-holes-opens-up'),
    ('KTVU: genealogist in the case speaks out', 'https://ktvu.com/news/critical-genealogist-in-golden-state-killer-case-speaks-out-about-her-role'),
    ('ABC15: DNA collected from his car while he shopped', 'https://www.abc15.com/news/national/golden-state-killer-dna-that-led-to-suspects-arrest-was-collect-from-his-car-while-he-shopped'),
    ('CNN: the brother who pushed the DNA database law', 'https://edition.cnn.com/2018/04/26/us/golden-state-killer-dna-database-trnd'),
    ('UC Berkeley Journalism: Proposition 69 (2004)', 'https://projects.journalism.berkeley.edu/election2004/archives/2004/11/dna_fingerprint.html'),
    ('Forensic Magazine: cases solved with forensic genetic genealogy', 'https://www.forensicmag.com/594940-How-Many-Cases-Have-Been-Solved-with-Forensic-Genetic-Genealogy/'),
    ('KSL: how a Utah case upended GEDmatch', 'https://www.ksl.com/article/46560537/how-a-utah-assault-case-upended-the-cutting-edge-dna-website-that-caught-the-golden-state-killer'),
    ('Scripps/10News: DOJ policy on genealogy searches', 'https://www.10news.com/news/national/new-doj-policy-limits-how-authorities-can-use-genealogy-services-to-solve-crimes'),
    ('ABC30: sentencing hearing', 'https://abc30.com/golden-state-killer-sentencing-sacramento-joseph-deangelo-hearing/6381802/'),
    ('NBC News: sentenced to life without parole', 'https://www.nbcnews.com/news/us-news/golden-state-killer-joseph-deangelo-sentenced-life-without-possibility-parole-n1237670'),
    ('ABC News: why he stopped (Paul Holes)', 'https://abcnews.com/US/golden-state-killer-stopped-murder-spree-investigator/story?id=54906116'),
    ('A&E: prosecutor doubts he stopped in 1986', 'https://www.aetv.com/articles/golden-state-killer-prosecutor-doesnt-think-joseph-deangelo-stopped-killing-in-1986'),
    ('Fox 32/AP: "inner person" Jerry', 'https://www.fox32chicago.com/news/golden-state-killer-pleads-guilty-to-murders-said-inner-person-drove-him'),
    ('Wikipedia: Joseph James DeAngelo (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Joseph_James_DeAngelo'),
  ],
}

GSK_NOTE = ('Real photos and records come first; where none exist, the video uses AI-generated reenactment illustrations (ChatGPT) with no real faces. '
            'Licences are as stated on the source pages. Victims are shown only through photos their families or agencies made public.')
GSK_PROD = ['Korean narration: Google Gemini text-to-speech (voice Leda)', 'Reenactment illustrations: generated with ChatGPT', 'Maps, timelines and title cards: made by Jinju Archive']

C, MX = 'https://commons.wikimedia.org/wiki/File:', 'https://mixkit.co/free-stock-video/'
PD, ML = 'Public domain', 'Mixkit Stock Video Free License'
PH = {
  'slug': 'patty-hearst', 'no': '002', 'title': 'Patty Hearst', 'ko': '패티 허스트',
  'note': ('Real photos and records come first; mood scenes use Mixkit stock footage, which is illustrative and does not show the actual events. '
           'Licences are as stated on the source pages.'),
  'visuals': [  # (what, licence, author, url), in the order of credits.txt
    ('Hibernia Bank robbery, security camera frame (Donald DeFreeze)', PD, 'FBI', C + 'SLA-DonaldD-Hibernia(300).jpg'),
    ('Hibernia Bank robbery, security camera frame (April 1974)', PD, 'Closed circuit security camera', C + 'Patty_Hearst_takes_part_in_the_April_1974_Hiberna_bank_raid_with_other_SLA_members.jpg'),
    ('Hibernia Bank robbery, security camera frame', PD, "Hibernia Bank's security camera", C + 'Hearst-hibernia-yell.jpg'),
    ('Hibernia Bank robbery, security camera frame', PD, 'Closed circuit security camera', C + 'Patty_Hearst-_Hibernia_bank_robbery.jpg'),
    ('FBI wanted poster', PD, 'Federal Bureau of Investigation', C + 'Patty_Hearst_FBI_poster.jpg'),
    ('FBI wanted poster (crop)', PD, 'United States Government, Federal Bureau of Investigation', C + 'Patti_Hearst_et._al._wanted_poster_01.jpg'),
    ('Stock video: shed in the forest closed with a padlock', ML, 'matthiasgroeneveld', MX + 'shed-in-the-forest-closed-with-a-padlock-2501/'),
    ('Stock video: street lamps at night', ML, 'jibaroartz', MX + 'street-lamps-at-night-3526/'),
    ('William Randolph Hearst', PD, 'Harris & Ewing, photographer', C + 'HEARST,_WILLIAM_RANDOLPH_LCCN2016858735.jpg'),
    ('Randolph A. Hearst (1940)', PD, 'Unknown, dedicated to Bettmann Archive', C + 'Randolph_A._Hearst_1940_(cropped).jpg'),
    ('Stock video: dancer in the dark, back view', ML, 'edgarfernandez', MX + 'dancer-in-the-dark-back-view-1038/'),
    ('Stock video: point of view driving across a road', ML, 'marcolopez', MX + 'point-of-view-driving-across-a-road-44650/'),
    ('Stock video: police car lights flashing', ML, 'Mixkit', MX + 'police-car-lights-flashing-17376/'),
    ('Symbionese Liberation Army congressional report cover', PD, 'A product of the United States Government', C + 'Symbionese_Liberation_Army_congressional_report_cover_01.jpg'),
    ('Symbionese Liberation Army flag', PD, 'Wikimedia Commons', C + 'Symbionese_Liberation_Army_flag.png'),
    ('Donald DeFreeze mugshot (1973)', PD, 'FBI', C + 'Donald_David_DeFreeze_mugshot_1973.jpg'),
    ('Stock video: flipping through a newspaper', ML, 'mixkit', MX + 'pov-flipping-through-a-newspaper-41192/'),
    ('Hearst Building, San Francisco (2013)', 'CC BY-SA 3.0', 'Wikimedia Commons', C + 'Hearst_Building,_San_Francisco_(2013)_-_1.JPG'),
    ('Stock video: young adult reading the newspaper', ML, 'm0de0n', MX + 'young-adult-reading-the-newspaper-34190/'),
    ('Stock video: man reading the newspaper with a cup of coffee', ML, 'mixkit', MX + 'intellectual-man-reading-the-newspaper-with-a-cup-of-coffee-41191/'),
    ('Stock video: candle lighting in the dark', ML, 'edgarfernandez', MX + 'candle-lighting-in-the-dark-3458/'),
    ('Stock video: reel-to-reel tape recorder, close-up', ML, 'mixkit', MX + 'the-camera-gets-closer-to-vintage-reel-to-reel-tape-recorder-placed-52198/'),
    ('Stock video: vinyl records and a reel-to-reel tape recorder', ML, 'mixkit', MX + 'the-camera-pans-on-a-vintage-vinyl-records-and-a-52199/'),
    ('Stock video: blurry lights form a police car', ML, 'ivz', MX + 'blurry-lights-form-a-police-car-47491/'),
    ('Stock video: a calm street in Paris', ML, 'dubassy', MX + 'a-calm-street-in-paris-4348/'),
    ('Emily Harris', PD, 'Wikimedia Commons', C + 'Emily_Harris_(SLA).jpg'),
    ('Stock video: couple getting off a van in a parking lot', ML, 'rubenvelasco', MX + 'romantic-couple-getting-off-a-van-in-a-parking-lot-45380/'),
    ('Stock video: glass bottle breaking in slow motion', ML, 'Mixkit', MX + 'glass-bottle-breaking-in-slow-motion-28413/'),
    ('Stock video: road trip aboard a van', ML, 'mixkit', MX + 'road-trip-as-a-couple-aboard-a-van-41582/'),
    ('Stock video: car driving on an empty country road', ML, 'Mixkit', MX + 'car-driving-on-an-empty-road-in-the-countryside-28777/'),
    ('Stock video: wood burning in a fireplace', ML, 'kovalrk', MX + 'wood-burning-in-a-fireplace-1242/'),
    ('Stock video: people walking in front of a building', ML, 'dubassy', MX + 'people-walking-in-front-of-a-building-4169/'),
    ('Patty Hearst (1975)', PD, 'Wikimedia Commons', C + '1975_Patty_Hearst.jpg'),
    ('Patty Hearst booking photo', PD, 'Wikimedia Commons', C + 'PattyHearstmug.jpg'),
    ('Patty Hearst escorted by marshals', 'CC BY 4.0', 'Wikimedia Commons', C + 'Patty_Hearst_escorted_by_marshals.jpg'),
    ('Stock video: judge pronounces sentence in court', ML, 'ivz', MX + 'judge-pronounces-sentence-in-court-46820/'),
    ('F. Lee Bailey', 'CC BY-SA 2.0', 'Wikimedia Commons', C + 'F._Lee_Bailey.jpg'),
    ('Stock video: judge shows money on table', ML, 'ivz', MX + 'judge-shows-money-on-table-46117/'),
    ('Jimmy Carter, official portrait (1977)', PD, 'The White House', C + 'Official_Portrait_of_Jimmy_Carter_(1977).jpg'),
    ('Patty Hearst and Bernard Shaw (1979)', 'CC BY 4.0', 'Rick Meyer, Los Angeles Times', C + 'Patty_Hearst_and_Bernard_Shaw,_1979.jpg'),
    ('Bill Clinton, official portrait', PD, 'Wikimedia Commons', C + 'Official_Portrait_of_President_William_Jefferson_Clinton_(3x4_cropped).jpg'),
    ('Stock video: houses in the suburbs from above', ML, 'marcolopez', MX + 'view-from-above-to-houses-in-the-suburbs-3420/'),
  ],
  'facts': [
    ('Wikipedia: Patty Hearst (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Patty_Hearst'),
    ('History.com: Patty Hearst kidnapped', 'https://www.history.com/this-day-in-history/february-4/patty-hearst-kidnapped'),
    ('Britannica: Patty Hearst', 'https://www.britannica.com/biography/Patty-Hearst'),
    ('Encyclopedia.com: Hearst, Patty', 'https://encyclopedia.com/law/encyclopedias-almanacs-transcripts-and-maps/hearst-patty'),
    ('Famous Trials: chronology', 'https://famous-trials.com/pattyhearst/2198-chronology'),
    ('Crime Magazine: LAPD raid leaves six SLA members dead (1974)', 'https://crimemagazine.com/lapd-raid-leaves-six-sla-members-dead-1974'),
    ('PBS NewsHour: Jeffrey Toobin on the Patty Hearst story', 'https://www.pbs.org/newshour/show/victim-becomes-criminal-fresh-look-story-patty-hearst'),
    ('Wikipedia: Sara Jane Olson', 'https://en.wikipedia.org/wiki/Sara_Jane_Olson'),
    ('PBS American Experience: Myrna Opsahl', 'https://www.pbs.org/wgbh/americanexperience/features/guerrilla-myrna-opsahl'),
    ('UPI (2002): Hearst ready for SLA trial showdown', 'https://www.upi.com/Top_News/2002/01/23/Hearst-ready-for-SLA-trial-showdown/66661011818959/'),
    ('KQED: 40 years ago today, Patty Hearst kidnapped in Berkeley', 'https://www.kqed.org/news/125209/40-years-ago-today-patty-hearst-kidnapped-in-berkeley'),
    ('Crime+Investigation: the arrest', 'https://www.crimeandinvestigation.co.uk/crime-files/sla-kidnap-of-patty-hearst/arrest'),
    ('Wikipedia: Symbionese Liberation Army', 'https://en.wikipedia.org/wiki/Symbionese_Liberation_Army'),
    ('Slate (2002): What is the Symbionese Liberation Army?', 'https://www.slate.com/articles/news_and_politics/explainer/2002/01/what_is_the_symbionese_liberation_army.html'),
    ('PBS American Experience: rise and fall of the SLA', 'https://www.pbs.org/wgbh/americanexperience/features/guerrilla-rise-and-fall-symbionese-liberation-army/'),
    ('The Michigan Daily archive (trial coverage)', 'https://digital.bentley.umich.edu/midaily/mdp.39015071754548/576'),
    ('UC Berkeley Library digital collections (trial coverage)', 'https://digicoll.lib.berkeley.edu/record/117527'),
    ('SF State DIVA: KPIX film after the Hibernia robbery', 'https://diva.sfsu.edu/bundles/239874'),
    ('CBS LA: SWAT officers on the biggest shootout in LA history', 'https://www.cbsnews.com/losangeles/news/swat-officers-talk-exclusively-to-cbs2s-pat-harvey-about-biggest-shootout-in-las-history/'),
    ('CBS SF: husband of Patty Hearst dies at 68', 'https://cbsnews.com/sanfrancisco/news/husband-of-patty-hearst-dies-at-68'),
  ],
  'prod': [  # raw HTML, written here
    'Korean narration: AI voice',
    'Mood scenes: Mixkit stock footage, illustrative only',
    'Music: "Lightless Dawn" by Kevin MacLeod (<a href="https://incompetech.com">incompetech.com</a>), licensed under <a href="http://creativecommons.org/licenses/by/4.0/">Creative Commons: By Attribution 4.0</a>',
    'Maps, timelines and title cards: made by Jinju Archive',
  ],
}

HS = {
  'slug': 'robert-hanssen', 'no': '003', 'title': 'Robert Hanssen', 'ko': '로버트 핸슨',
  'note': ('Real photos, FBI evidence photos and court records come first; news stills (CBS 60 Minutes, press photos) are used for commentary. '
           'Mood scenes use Mixkit stock footage, which is illustrative and does not show the actual events. Licences are as stated on the source pages.'),
  'visuals': [[w, l.replace('Press photo, used for commentary', 'Used for commentary') , a, u] for w, l, a, u in json.load(open('hs_visuals.json', encoding='utf-8'))],
  'facts': [
    ('FBI affidavit in support of the criminal complaint, U.S. v. Robert Philip Hanssen (2001)', 'https://www.fbi.gov/file-repository/counterintelligence/hanssen-affidavit.pdf'),
    ('U.S. DOJ Office of the Inspector General: review of the FBI and Robert Hanssen (2003)', 'https://oig.justice.gov/special/0308/index.htm'),
    ('Commission for the Review of FBI Security Programs (Webster report, 2002)', 'https://irp.fas.org/agency/doj/fbi/websterreport.html'),
    ('FAS: Hanssen case photos and documents', 'https://irp.fas.org/ops/ci/hanssenphotos.htm'),
    ('CBS News 60 Minutes: Robert Hanssen (2001)', 'https://www.youtube.com/watch?v=FYWZczIUJaI'),
    ('CBS News: To Catch a Spy (Brian Kelley, 2003)', 'https://www.cbsnews.com/news/to-catch-a-spy-21-08-2003/'),
    ('Wikipedia: Robert Hanssen (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Robert_Hanssen'),
    ('Wikipedia: Brian Kelley (CIA officer)', 'https://en.wikipedia.org/wiki/Brian_Kelley_(CIA_officer)'),
    ('Wikipedia: Boris Yuzhin', 'https://en.wikipedia.org/wiki/Boris_Yuzhin'),
    ("Wikipedia: Eric O'Neill", 'https://en.wikipedia.org/wiki/Eric_O%27Neill'),
    ("International Spy Museum: Robert Hanssen's PalmPilot", 'https://www.spymuseum.org/exhibition-experiences/about-the-collection/collection-highlights/robert-hanssen-s-palmpilot/'),
    ('ABC News: Spycatcher, bringing down Robert Hanssen', 'https://abcnews.go.com/2020/story?id=123776'),
    ('Washington Post (2001): book says FBI was told in 1990 Hanssen might be a spy', 'https://www.washingtonpost.com/archive/politics/2001/12/16/book-says-fbi-was-told-in-90-hanssen-might-be-spy/bf02236d-7b30-4763-b800-59d8adb5906e/'),
    ('The Harvard Crimson (2003): Opening the doors of Opus Dei', 'https://www.thecrimson.com/article/2003/4/10/opening-the-doors-of-opus-dei/'),
    ('Washington Times (2011): Brian Kelley, veteran counterspy, dies at 68', 'https://m.washingtontimes.com/news/2011/sep/20/brian-kelley-veteran-counterspy-dies-at-68/'),
    ('Tampa Bay Times (2001): a spy tells of life in shadows (Boris Yuzhin)', 'https://www.tampabay.com/archive/2001/06/09/danger-deceit-a-spy-tells-of-life-in-shadows/'),
  ],
  'prod': [
    'Korean narration: AI voice; English subtitles translated by Jinju Archive',
    'Mood scenes: Mixkit stock footage, illustrative only',
    'Outro illustration and thumbnail: generated with ChatGPT (thumbnail uses the real FBI portrait and booking photo)',
    'Music: "Lightless Dawn" by Kevin MacLeod (<a href="https://incompetech.com">incompetech.com</a>), licensed under <a href="http://creativecommons.org/licenses/by/4.0/">Creative Commons: By Attribution 4.0</a>',
    'Timelines, maps and title cards: made by Jinju Archive',
  ],
}

ET = {
  'slug': 'emmett-till', 'no': '004', 'title': 'Emmett Till', 'ko': '에밋 틸',
  'note': ('Real photos and documents come first: 1955 Jet magazine photos (public domain, copyright never renewed), the FBI 2006 report and '
           'U.S. government photos. Name tags were added to two photos. Mood scenes use Mixkit stock footage, which is illustrative and does not show the actual events. '
           'Licences are as stated on the source pages.'),
  'visuals': json.load(open('et_visuals.json', encoding='utf-8')),
  'facts': [
    ('FBI Prosecutive Report of Investigation Concerning Emmett Till (2006), FBI Vault', 'https://vault.fbi.gov/Emmett%20Till%20'),
    ('PBS American Experience: The Murder of Emmett Till, timeline', 'https://www.pbs.org/wgbh/americanexperience/features/till-timeline/'),
    ('PBS American Experience: The trial of J.W. Milam and Roy Bryant', 'https://www.pbs.org/wgbh/americanexperience/features/emmett-trial-jw-milam-and-roy-bryant'),
    ('PBS American Experience: Roy and Carolyn Bryant and J.W. Milam', 'https://www.pbs.org/wgbh/americanexperience/features/emmett-biography-roy-carolyn-bryant-and-jw-milam'),
    ('PBS American Experience: Moses and Elizabeth Wright', 'https://www.pbs.org/wgbh/americanexperience/features/emmett-biography-moses-and-elizabeth-wright'),
    ('PBS American Experience: Sheriff Clarence Strider', 'https://www.pbs.org/wgbh/americanexperience/features/emmett-biography-sheriff-clarence-strider'),
    ('Famous Trials (UMKC Law): the abduction', 'https://famous-trials.com/emmetttill/1754-abduction'),
    ('Mississippi Today (2024): Moses Wright identified Emmett Till\'s killers', 'https://mississippitoday.org/2024/09/21/on-this-day-in-1955-moses-wright-identified-emmett-till-killers-2/'),
    ('Emmett Till Interpretive Center: Till app', 'https://tillapp.emmett-till.org/items/show/3'),
    ('AP via KSAT (2022): 1955 warrant in Emmett Till case found', 'https://www.ksat.com/news/national/2022/06/29/1955-warrant-in-emmett-till-case-found-family-seeks-arrest/'),
    ('Axios (2022): grand jury declines to indict Carolyn Bryant Donham', 'https://www.axios.com/2022/08/09/emmett-till-accuser-grand-jury'),
    ('AP via KAXE (2023): Carolyn Bryant Donham dies at 88', 'https://www.kaxe.org/news/2023-04-27/carolyn-bryant-donham-who-accused-emmett-till-before-he-was-lynched-dies-at-age-88'),
    ('Zinn Education Project: Rosa Parks and Emmett Till', 'https://www.zinnedproject.org/news/tdih/rosa-parks-emmett-till/'),
    ('Smithsonian Magazine (2009): museum to receive Emmett Till\'s casket', 'https://www.smithsonianmag.com/smithsonian-institution/african-american-history-museum-to-receive-emmett-tills-casket-15807840/'),
    ('The Root: Emmett Till memorial, vandalized for more than 10 years, is now bulletproof', 'https://www.theroot.com/emmett-till-memorial-marred-by-vandalism-for-more-than-10-years-is-now-bullet-proof'),
    ('The Root (2017): Simeon Wright dies at 74', 'https://www.theroot.com/simeon-wright-cousin-who-witnessed-emmett-tills-kidnap-1799939564'),
    ('Wikipedia: Emmett Till (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Emmett_Till'),
  ],
  'prod': [
    'Korean narration: AI voice; English subtitles translated by Jinju Archive',
    'Mood scenes: Mixkit stock footage, illustrative only',
    'Verdict card: a newspaper-style graphic made by Jinju Archive, not a real front page',
    'Outro illustration: generated with ChatGPT',
    'Music: "Lightless Dawn" by Kevin MacLeod (<a href="https://incompetech.com">incompetech.com</a>), licensed under <a href="http://creativecommons.org/licenses/by/4.0/">Creative Commons: By Attribution 4.0</a>',
  ],
}

AZ = {
  'slug': 'azaria-chamberlain', 'no': '005', 'title': 'Azaria Chamberlain', 'ko': '아자리아 체임벌린',
  'note': ('Real photos, court and inquiry documents, the 1986 ABC news bulletin and Canberra Times pages (via Trove) come first. '
           'Newspaper pages, Chamberlain family photos and National Museum of Australia images are used for news reporting and commentary; '
           'two court buildings are present-day stand-ins. Mood scenes use Mixkit stock footage, which is illustrative and does not show the actual events. '
           'Licences are as stated on the source pages.'),
  'visuals': json.load(open('az_visuals.json', encoding='utf-8')),
  'facts': [
    ('NT Coroner, Inquest into the death of Azaria Chantel Loren Chamberlain [2012] NTMC 020', 'https://localcourt.nt.gov.au/sites/default/files/decisions/2012NTMC020.htm'),
    ('Royal Commission of Inquiry into Chamberlain Convictions (Morling, 1987), chapter summaries by Dr Robert N. Moles, part 1', 'http://www.netk.net.au/NT/NT18.asp'),
    ('Royal Commission (Morling, 1987), chapter summaries, part 2', 'http://www.netk.net.au/NT/NT19.asp'),
    ('NT Government: Morling report appendices', 'https://cmsexternal.nt.gov.au/__data/assets/pdf_file/0005/209057/azaria-hamberlain-appendix-av-web.pdf'),
    ('National Museum of Australia: Defining Moments, Azaria Chamberlain inquest', 'https://www.nma.gov.au/defining-moments/resources/azaria-chamberlain-inquest'),
    ("National Museum of Australia: Azaria Chamberlain's dress", 'https://www.nma.gov.au/explore/collection/highlights/azaria-chamberlain-dress'),
    ('National Museum of Australia: Chamberlain trial drawings', 'https://www.nma.gov.au/explore/collection/highlights/chamberlain-trial-drawings'),
    ('Sydney Morning Herald (from The Age, 1982): Azaria, the trial begins', 'https://www.smh.com.au/traveller/national/from-the-archives-1982-azaria-the-trial-begins-20190904-p52nw5.html'),
    ('AP via Al Jazeera (2012): coroner finds dingo took Australian baby', 'https://www.aljazeera.com/news/2012/06/12/coroner-finds-dingo-took-australian-baby'),
    ('SBS/AAP (2010): notes reveal why Chamberlain convicted', 'https://www.sbs.com.au/news/article/notes-reveal-why-chamberlain-convicted/oc1f232qr'),
    ('SBS/AAP (2017): Michael Chamberlain dies aged 72', 'https://www.sbs.com.au/news/article/michael-chamberlain-dies-aged-72/wg8ari0p5'),
    ("TIME (2014): Why that 'dingo's got my baby' line isn't funny", 'https://time.com/3537456/dingo-got-my-baby/'),
    ('Border Mail (2010): yes, a dingo could have killed Azaria', 'https://www.bordermail.com.au/story/892999/yes-a-dingo-could-have-killed-azaria/'),
    ('Dianne Johnson, From Fairy to Witch, Australian Journal of Cultural Studies (1984)', 'https://freotopia.org/readingroom/serial/AJCS/2.2/Johnson.html'),
    ('Adventist Record (2023): the case that shocked a nation', 'https://record.adventistchurch.com/2023/09/12/1980-1985-the-case-that-shocked-a-nation/'),
    ('Lindy Chamberlain-Creighton: rumors and facts', 'https://lindychamberlain.com/rumors-and-facts/'),
    ('Mamamia (2019): Lindy Chamberlain on her children', 'https://mamamia.com.au/lindy-chamberlain-children'),
    ('New Idea (2020): Lindy Chamberlain\'s kids', 'https://www.newidea.com.au/news/lindy-chamberlain-kids/'),
    ('Australian Museum: Dingo', 'https://australian.museum/learn/animals/mammals/dingo/'),
    ('Wikipedia: Death of Azaria Chamberlain (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Death_of_Azaria_Chamberlain'),
  ],
  'prod': [
    'Korean narration: AI voice; English subtitles translated by Jinju Archive',
    'Mood scenes: Mixkit stock footage, illustrative only',
    'Music: "Lightless Dawn" by Kevin MacLeod (<a href="https://incompetech.com">incompetech.com</a>), licensed under <a href="http://creativecommons.org/licenses/by/4.0/">Creative Commons: By Attribution 4.0</a>',
    'Maps, timelines and title cards: made by Jinju Archive',
  ],
}

KP = {
  'slug': 'natascha-kampusch', 'no': '006', 'title': 'Natascha Kampusch', 'ko': '나타샤 캄푸시',
  'note': ('Austrian police handout photos (the missing-person portrait and the garage, via press agencies) are used for news reporting and commentary. '
           'The route down to the cellar is an AI reconstruction made with Google Flow and is labelled RECONSTRUCTION in the video; it does not show the real place. '
           'Present-day photos of Strasshof and Vienna are Wikimedia Commons images. Mood scenes use Mixkit stock footage, which is illustrative and does not show the actual events. '
           'Licences are as stated on the source pages.'),
  'visuals': json.load(open('kp_visuals.json', encoding='utf-8')),
  'facts': [
    ('Austrian Parliament, Interior Committee subcommittee: Kommuniqué on the Kampusch case reviews, 243/KOMM XXIV. GP (2012-06-28)', 'https://www.parlament.gv.at/PAKT/VHG/XXIV/KOMM/KOMM_00243/index.shtml'),
    ('The Guardian (2010): Natascha Kampusch interview, by Jon Ronson', 'http://www.theguardian.com/world/2010/sep/11/natascha-kampusch-interview'),
    ('Mail & Guardian (2006): Austrian girl found after eight years of captivity', 'https://mg.co.za/article/2006-08-24-austrian-girl-found-after-eight-years-of-captivity'),
    ('Fox/AP (2006): Austrian girl escaped after 8 years while captor made a cellphone call', 'https://www.foxnews.com/story/austrian-girl-escaped-after-8-years-while-captor-made-a-cellphone-call'),
    ('UPI (2006): Austrian girl captive 8 years escapes', 'https://www.upi.com/Top_News/2006/08/24/Austrian-girl-captive-8-years-escapes/20641156438479/'),
    ("BBC News (2006): Austrian girl's eight-year ordeal", 'http://news.bbc.co.uk/2/hi/europe/5285048.stm'),
    ('Der Standard (2006): 2.7 million watched the Kampusch interview on ORF and RTL', 'https://www.derstandard.at/story/2577892/27-millionen-bei-kampusch-interview-im-orf-und-rtl'),
    ('Al Jazeera (2006): Austrians still shocked by kidnap story', 'https://www.aljazeera.com/news/2006/9/8/austrians-still-shocked-by-kidnap-story'),
    ("International Herald Tribune (2006): Natascha Kampusch's open letter", 'https://www.nytimes.com/2006/08/28/world/europe/28iht-web.0828aletter.2617398.html'),
    ('Irish Times: Police failed to follow leads in kidnapping', 'https://www.irishtimes.com/news/police-failed-to-follow-leads-in-kidnapping-1.1218218'),
    ('Irish Times: Kampusch kidnapper identified shortly after seizure', 'https://www.irishtimes.com/news/kampusch-kidnapper-identified-shortly-after-seizure-report-1.891964'),
    ('profil: Kampusch, interior ministry and investigation errors', 'https://www.profil.at/home/kampusch-innenministerium-ermittlungsfehler-275887'),
    ('ČT24 (2010): Former Kampusch investigator shot himself', 'https://ct24.ceskatelevize.cz/clanek/svet/byvaly-vysetrovatel-pripadu-kampuschove-se-zastrelil-207927'),
    ('hvg.hu (2010): Holzapfel acquitted', 'https://hvg.hu/vilag/20100830_felmentettek_kampusch_ugy'),
    ('ABC News (2008): Austrian captive buys house owned by kidnapper', 'https://abcnews.go.com/International/story?id=4871014'),
    ('Gulf Times (2013): Kampusch kidnapper acted alone, say experts', 'https://gulf-times.com/story/349228/kampusch-kidnapper-acted-alone-say-experts'),
    ('The Vienna Review (2013): No second kidnapper', 'https://theviennareview.at/archives/2013/no-second-kidnapper'),
    ('France 24 (2013): Kampusch kidnapper acted alone, FBI inquiry', 'http://www.france24.com/en/20130415-kampusch-kidnapper-acted-alone-fbi-inquiry-priklopil-austria/'),
    ("Gulf News (2016): Life 'a jail' after kidnap ordeal, Kampusch says 10 years on", 'https://gulfnews.com/amp/story/world%2Feurope%2Flife-a-jail-after-kidnap-ordeal-says-austrian-kampusch-10-years-on-1.1865193'),
    ("vienna.at (2019): Kampusch's book Cyberneider against online hate", 'https://www.vienna.at/natascha-kampusch-will-mit-neuem-buch-cyberneider-hass-im-netz-bekaempfen/6382051'),
    ('Natascha Kampusch, "3,096 Days" (memoir, 2010)', 'https://archive.org/details/3096days0000kamp'),
    ('Natascha Kampusch, "10 Years of Freedom" (2016)', 'https://archive.org/details/10yearsoffreedom0000kamp'),
    ('Allan Hall and Michael Leidig, "Girl in the Cellar" (2006)', 'https://archive.org/details/girlincellarnata0000alla'),
    ('Austrian Parliament: Kommuniqué 243/KOMM XXIV. GP (2012), full PDF', 'https://www.parlament.gv.at/dokument/XXIV/KOMM/243/fname_257602.pdf'),
    ('Austrian Parliament press release PK 152 (2008-02-26)', 'https://www.parlament.gv.at/aktuelles/pk/jahr_2008/pk0152'),
    ('Austrian Criminal Code § 99 (false imprisonment), current text', 'https://www.jusline.at/gesetz/stgb/paragraf/99'),
    ("News 22/2008: interview with the kidnapper's mother", 'https://www.news.at/menschen/natascha-kampusch-mutter-interview'),
    ("News (2008): exclusive interview with the kidnapper's mother", 'https://www.news.at/a/news-exklusiv-die-mutter-natascha-kampuschs-entfuehrer-interview-207292'),
    ("News (2006): Ernst Holzapfel's written statement", 'https://www.news.at/news/holzapfel-priklopil'),
    ('Irish Times (2006-08-25): Kidnapper kills himself as girl he held for eight years flees', 'https://www.irishtimes.com/news/kidnapper-kills-himself-as-girl-he-held-for-eight-years-flees-1.1042558'),
    ("Irish Times (2006-08-31): Kidnapper's friend met captive last month", 'https://www.irishtimes.com/news/kidnapper-s-friend-met-captive-last-month-1.1044743'),
    ('Irish Times (2006-09-07): Kampusch interview excerpts (Reuters)', 'https://www.irishtimes.com/news/i-dreamt-of-cutting-off-his-head-if-i-d-had-an-axe-1.999300'),
    ('Irish Times (2006-09-08): Austrian kidnap girl bids farewell to dead captor', 'https://www.irishtimes.com/news/austrian-kidnap-girl-bids-farewell-to-dead-captor-1.796086'),
    ('Irish Times (2010-09-11): Jon Ronson interview with Natascha Kampusch', 'https://www.irishtimes.com/life-and-style/people/it-s-natural-that-you-would-adapt-to-identify-with-your-kidnapper-1.649682'),
    ('Fox/AP (2006-08-30): Austrian kidnapper in rage before suicide', 'https://www.foxnews.com/story/austrian-kidnapper-in-rage-before-suicide'),
    ('Fox/AP (2006-08-31): Austrian kidnap victim has little contact with parents', 'https://foxnews.com/story/austrian-kidnap-victim-has-little-contact-with-parents.amp'),
    ('Fox/AP (2011-05-03): No compensation for Austrian girl held in dungeon', 'https://www.foxnews.com/world/lawyer-no-comp-for-austrian-girl-held-in-dungeon'),
    ('NBC/AP (2006-09-08): Austrian kidnapper buried under false name', 'https://www.nbcnews.com/news/amp/wbna14732169'),
    ('NBC (2006-10-11): Kampusch interview with Kurier', 'https://www.nbcnews.com/id/wbna11497259'),
    ('NBC/AP (2007-01-03): Austrian teen describes life after captivity', 'https://www.nbcnews.com/news/amp/wbna16457758'),
    ("NBC (2010-07-15): Friend of Austrian girl's abductor to go on trial", 'https://www.nbcnews.com/id/wbna38255423'),
    ('CBS/AP (2010): Kampusch book "3,096 Days" details abuse', 'https://www.cbsnews.com/news/natascha-kampusch-new-book-3096-days-austrian-kidnap-victim-details-8-1-2-years-of-horror-abuse/'),
    ('NZ Herald / The Independent (2006-08-27): Team helps victim reclaim life', 'https://nzherald.co.nz/world/professional-team-help-victim-reclaim-life-after-years-in-paedophiles-lair/CO3GXIGGQR25WMGU7YUWNLREIM'),
    ('NZ Herald (2006): Natascha to speak in TV interview', 'https://www.nzherald.co.nz/world/natascha-to-speak-in-tv-interview/RXZNEQWOM55VYLHZQCLEFSVQU4'),
    ('NZ Herald (2010-09-06): Book excerpts on life in the cellar', 'https://nzherald.co.nz/world/i-saw-suicide-as-only-way-out-of-life-of-hell-in-cellar-kampusch/KTL44Z72Z6MVVAZZQX7IWMYC2E'),
    ('Der Standard (2006): Court psychiatrist Reinhard Haller on the kidnapper', 'https://www.derstandard.at/story/2569015/gerichtspsychiater-entfuehrer-wollte-normal-mit-natascha-leben'),
    ('Falter 35/2006: An der Nordbahn', 'https://www.falter.at/zeitung/20060830/an-der-nordbahn'),
    ('Falter 35/2006: Unter Triebtätern (Reinhard Eher)', 'https://www.falter.at/zeitung/20060830/unter-triebtaetern'),
    ('Falter 35/2006: interview with Paulus Hochgatterer', 'https://www.falter.at/zeitung/20060830/natascha-muss-sehr-stark-sein'),
    ('Falter 37/2006: Priklopil (reader question)', 'https://www.falter.at/zeitung/20060913/priklopil'),
    ('Falter (2008-09-24): Martin Wabl and the Kampusch case', 'https://www.falter.at/zeitung/20080924/martin-wabl-und-der-fall-kampusch'),
    ('Falter (2008-09-24): Der sechste Sinn', 'https://www.falter.at/zeitung/20080924/der-sechste-sinn'),
    ("Falter 10/2013: Jenseits (on Ludwig Koch's book)", 'https://www.falter.at/zeitung/20130306/jenseits'),
    ('Falter 12/2026: Why ORF stopped a documentary on Natascha Kampusch', 'https://www.falter.at/zeitung/20260317/warum-der-orf-eine-doku-ueber-natascha-kampusch-stoppte'),
    ('Tagesspiegel (2007): Natascha Kampusch and the quiet neighbour', 'https://www.tagesspiegel.de/gesellschaft/geschichte/natascha-kampusch-und-der-stille-nachbar-1531213.html'),
    ('Tagesspiegel/dpa (2016-08-22): Police and political failures', 'https://www.tagesspiegel.de/gesellschaft/panorama/schwere-pannen-und-vertuschung-seitens-polizei-und-politik-3750082.html'),
    ('Berliner Zeitung/dpa (2023-03-01): Natascha Kampusch interview', 'https://www.berliner-zeitung.de/article/321650'),
    ('Spiegel (2013-11-06): The puzzling death of Colonel Kröll', 'https://www.spiegel.de/panorama/justiz/fall-kampusch-der-suizid-des-ermittlers-kroell-a-932107.html'),
    ('Abendzeitung/dpa (2010-08-23): Did police cover up mistakes?', 'https://www.abendzeitung-muenchen.de/panorama/entfuehrungsfall-kampusch-vertuschte-die-polizei-fehler-art-124334'),
    ('6abc/AP (2010-01-08): Prosecutors close accomplice probe', 'https://6abc.com/archive/7207480/'),
    ('vol.at (2010-01-08): Kampusch kidnapper acted alone, authorities say', 'https://www.vol.at/behrden-kampusch-entfhrer-handelte-allein/1916834'),
    ('RTV SLO (2010): Priklopil had no accomplice', 'https://www.rtvslo.si/svet/priklopil-ni-imel-sodelavca-pri-ugrabitvi-kampuscheve/220833'),
    ('vol.at (2007-08-07): Interview with Brigitta Sirny', 'https://www.vol.at/verzweifelte-jahre-mein-leben-ohne-natascha/2461021'),
    ('vol.at (2007-08-13): Der Krieg der Eltern', 'https://www.vol.at/der-krieg-der-eltern/2459836'),
    ('vol.at (2007-08-20): Kampusch in ORF documentary', 'https://www.vol.at/kampusch-in-orf-doku-peiniger-tut-ihr-immer-mehr-leid/2458243'),
    ("vienna.at (2008-06-27): Kampusch's father sues for damages", 'https://www.vienna.at/kampusch-vater-klagt-auf-schadenersatz/2328809'),
    ('vienna.at (2011-10-20): Ludwig Koch arrested', 'https://www.vienna.at/natascha-kampuschs-vater-ludwig-koch-festgenommen/3060515'),
    ('vienna.at (2013-02-18): Kampusch on Günter Jauch and in Spiegel interview', 'https://www.vienna.at/natascha-kampusch-bei-guenter-jauch-und-im-spiegel-interview/3492855'),
    ('vienna.at (2013-04-15): Report finds no sign of further perpetrators', 'https://www.vienna.at/fall-natascha-kampusch-laut-bericht-keine-hinweise-auf-weitere-taeter/3547135'),
    ('vienna.at: Former Constitutional Court president Adamovich dies', 'https://www.vienna.at/ehemaliger-vfgh-prasident-adamovich-mit-91-jahren-gestorben/8789743'),
    ('Der Standard: Former Constitutional Court president Adamovich dies', 'https://www.derstandard.at/story/3000000224576/frueherer-vfgh-praesident-adamovich-gestorben'),
    ('ORF Wien (2013-02-18): Kampusch on her "inner prison"', 'https://wien.orf.at/v2/news/stories/2571978/'),
    ('ORF Wien (2013-04-13): Kampusch report, first details', 'https://wien.orf.at/m/v2/news/stories/2579833/index.html'),
    ('ORF Wien (2014-08-18): Policeman convicted', 'https://wien.orf.at/v2/news/stories/2663722/'),
    ("ORF Wien (2016-04-19): Doubts over Priklopil's suicide", 'https://wien.orf.at/v2/news/stories/2769502/'),
    ('web.de (2016-07-19): Kampusch ten years after the escape (ORF Thema Spezial)', 'https://web.de/magazine/panorama/natascha-kampusch-spricht-10-jahre-flucht-thema-spezial-31693416'),
    ('web.de (2026): ORF documentary with the Kampusch family', 'https://web.de/magazine/unterhaltung/filme-serien-kino/orf-strahlt-kampusch-doku-familie-herzzerreissend-42002816'),
    ('tt.com (2026-03): ORF pulls Kampusch documentary', 'https://www.tt.com/artikel/30929852/'),
    ('Salzburg24 (2026-03): ORF pulls Kampusch documentary', 'https://www.salzburg24.at/news/oesterreich/orf-zieht-notbremse-doku-ueber-natascha-kampusch-vorerst-abgesetzt-art-319689'),
    ("Salzburg24 (2016): Murder complaint over Priklopil's death", 'https://www.salzburg24.at/news/welt/fall-kampusch-anzeige-wegen-mordes-an-priklopil-art-116879'),
    ('Salzburg24 (2015-02-27): Former Supreme Court president Rzeszut acquitted', 'https://www.salzburg24.at/news/welt/ex-ogh-praesident-johann-rzeszut-freigesprochen-art-76492'),
    ('Salzburg24: Former Constitutional Court president Adamovich dies', 'https://www.salzburg24.at/news/oesterreich/frueherer-vfgh-praesident-adamovich-ist-tot-art-277336'),
    ("oe24 (2009-02-06): Purchase contract of Natascha's house", 'https://www.oe24.at/oesterreich/chronik/niederoesterreich/kaufvertrag-von-nataschas-haus-gibt-raetsel-auf/469588'),
    ('oe24 (2009-12-23): Adamovich fined in defamation case', 'https://www.oe24.at/oesterreich/chronik/adamovich-muss-10-000-euro-strafe-zahlen/704927'),
    ("oe24 (2010-08-29): Priklopil's friend Ernst H. acquitted", 'https://www.oe24.at/oesterreich/chronik/priklopil-freund-ernst-h-freigesprochen/1620019'),
    ("OÖN (2012-04-03): The dubious role of Priklopil's friend", 'https://www.nachrichten.at/panorama/chronik/Dubiose-Rolle-des-Priklopil-Freundes-naehrt-weiter-Zweifel'),
    ("Promiflash (2013-02-27): Kampusch's father makes accusations", 'https://www.promiflash.de/news/2013/02/27/natascha-kampusch-vater-erhebt-schlimme-vorwuerfe.html'),
    ('leinetal24/dpa (2013-02-27): "3096 Tage" premiere in Munich', 'https://www.leinetal24.de/welt/natascha-kampusch-3096-tage-premiere-muenchen-fassungslos-ueber-enthuellungsbuch-zr-2773114.html'),
    ('Taipei Times/AFP (2007-03-16)', 'https://www.taipeitimes.com/News/world/archives/2007/03/16/2003352526'),
    ('index.hu (2006-08-25)', 'https://index.hu/bulvar/nat5770/'),
    ('24ur.com (2009-05-07): Priklopil wanted to marry', 'https://www.24ur.com/novice/crna-kronika/priklopil-se-je-zelel-porociti.html'),
    ('World Athletics: Liese Prokop dies at 65', 'https://worldathletics.org/news/news/olympic-silver-medallist-prokop-dies-at-65'),
    ('Wikipedia: Ludwig Adamovich Jr. (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Ludwig_Adamovich_Jr'),
    ('Wikipedia (de): Herwig Haidinger (overview, cross-checked)', 'https://de.wikipedia.org/wiki/Herwig_Haidinger'),
    ('dewiki: Martin Wabl (overview, cross-checked)', 'https://dewiki.de/Lexikon/Martin_Wabl'),
    ('Wikipedia (de): Entführung von Natascha Kampusch (overview of the evaluation commission reports, cross-checked)', 'https://de.wikipedia.org/wiki/Entf%C3%BChrung_von_Natascha_Kampusch'),
    ('Wikipedia: Natascha Kampusch (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Natascha_Kampusch'),
  ],
  'prod': [
    'Korean narration: AI voice; English subtitles translated by Jinju Archive',
    'Mood scenes: Mixkit stock footage, illustrative only',
    'Cellar route: AI reconstruction (Google Flow), labelled in the video',
    'Music: "Lightless Dawn" by Kevin MacLeod (<a href="https://incompetech.com">incompetech.com</a>), licensed under <a href="http://creativecommons.org/licenses/by/4.0/">Creative Commons: By Attribution 4.0</a>',
    'Maps, timelines and title cards: made by Jinju Archive',
  ],
}

SG = {
  'slug': 'richard-sorge', 'no': '007', 'title': 'Richard Sorge', 'ko': '리하르트 조르게',
  'note': ('Most photos are Wikimedia Commons files, public domain or Creative Commons as stated on each source page, including the 1941 Sorge telegram photos from the Yeltsin Presidential Library. '
           'Several places and objects are shown with present-day or stand-in photos. '
           'Seven press and archive photos taken from other websites are used for news reporting and commentary; the rights holders are shown on each source page. '
           'Stock footage is illustrative and does not show the actual events. '
           'Licences are as stated on the source pages.'),
  'visuals': json.load(open('sg_visuals.json', encoding='utf-8')),
  'facts': [
    ('Hirakawa Yukio, "Sorge-Ozaki Incident: a historical-sociological approach", Applied Sociology Studies No. 47, Rikkyo University (2005)', 'https://rikkyo.repo.nii.ac.jp/record/1810/files/KJ00002418516.pdf'),
    ('Shimizu Ryotaro, NIDS Commentary No. 249 (2022): the Sorge incident, National Institute for Defense Studies, Japan', 'https://www.nids.mod.go.jp/english/publication/commentary/pdf/commentary249e.pdf'),
    ('Kulanov and Sharova, "New Aspects of the Case of Richard Sorge", Russian Japanology Review (2023)', 'https://www.japanreview.ru/jour/article/download/84/69'),
    ('US State Department, FRUS 1946 vol. VIII, document 339 (Ott and Meissinger)', 'https://history.state.gov/historicaldocuments/frus1946v08/d339'),
    ('CIA Studies in Intelligence: Recent Soviet Intelligence Revelations', 'https://www.cia.gov/resources/csi/static/Recent-Soviet-Intelligence-Revelations.pdf'),
    ('SCAP G-2 report on the Sorge case (1949), copy at Canadian Mysteries', 'https://canadianmysteries.ca/sites/norman/archives/governmentdocument/4962en.html'),
    ('Papers Past (Gisborne Herald, 1949-02-11): report on the Sorge spy ring', 'https://paperspast.natlib.govt.nz/newspapers/GISH19490211.2.66'),
    ('richardsorge.com: excerpts from 1951 press coverage', 'https://richardsorge.com/excerpts/1951/index.html'),
    ('UNT MoCat: catalogue record of the 1951 House Un-American Activities Committee hearings', 'https://mocat.library.unt.edu/catalog/684-359'),
    ('Wikipedia: Richard Sorge (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Richard_Sorge'),
    ('Wikipedia (ja): ゾルゲ事件 (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/ゾルゲ事件'),
    ('Wikipedia (ru): Зорге, Рихард (overview, cross-checked)', 'https://ru.wikipedia.org/wiki/Зорге'),
    ('nippon.com: Tokyo espionage, the legendary Soviet spy Richard Sorge', 'https://www.nippon.com/en/nipponblog/m00143/'),
    ('nippon.com (ja): ゾルゲ事件 series, part 1', 'https://www.nippon.com/ja/guide-to-japan/gu007001/'),
    ('nippon.com (ja): ゾルゲ事件 series, part 4', 'https://www.nippon.com/ja/guide-to-japan/gu007004/'),
    ('nippon.com (ja): ゾルゲ事件 series, part 5', 'https://www.nippon.com/ja/guide-to-japan/gu007005/'),
    ('nippon.com (ru): Sorge series, part 4', 'https://www.nippon.com/ru/views/gu007004/'),
    ('nippon.com (ru): Sorge series, part 5', 'https://www.nippon.com/ru/views/gu007005/'),
    ('nippon.com: introduction of the Sorge Files (Fesyun)', 'https://www.nippon.com/en/articles/-/13113'),
    ('nippon.com: Japan topics, Sorge files', 'https://nippon.com/en/japan-topics/bg900461'),
    ('nippon.com (ja): Japan topics, November 7', 'https://www.nippon.com/ja/japan-topics/today1107/'),
    ('nippon.com (es): news report, January 2022', 'https://www.nippon.com/es/news/yjj2022012701001/'),
    ("Murray Sayle, London Review of Books: review of Whymant's book on Sorge", 'https://www.lrb.co.uk/the-paper/v19/n10/murray-sayle/spying-doesn-t-get-any-better-than-this'),
    ('The New York Review of Books (1966): Master Spy', 'https://www.nybooks.com/articles/1966/05/12/master-spy/'),
    ("The Spectator (1996): The man they wouldn't believe", 'https://archive.spectator.co.uk/article/7th-december-1996/46/the-man-they-wouldnt-believe'),
    ('HistoryNet: The spy who saved the Soviets', 'https://historynet.com/the-spy-who-saved-the-soviets/'),
    ('HistoryNet: The traitor who inspired his country', 'https://historynet.com/the-traitor-who-inspired-his-country/'),
    ('Asia Times (2015): Did a forgotten Japanese journalist turn the tide of World War II?', 'https://asiatimes.com/2015/08/did-a-forgotten-japanese-journalist-turn-the-tide-of-world-war-ii/'),
    ('Literary Hub: Meet a bad man who became a truly great spy', 'https://lithub.com/meet-a-bad-man-who-became-a-truly-great-spy/'),
    ('Washington Free Beacon: A spy for Stalin', 'https://freebeacon.com/culture/a-spy-for-stalin/'),
    ('Andrew Nagorski: review of "The Impeccable Spy"', 'https://andrewnagorski.com/articles/impeccable-spy-review-stalins-man-tokyo'),
    ('Anne Applebaum (2007): How Hitler could have won', 'https://www.anneapplebaum.com/2007/10/25/how-hitler-could-have-won/'),
    ('Spartacus Educational: Richard Sorge', 'https://spartacus-educational.com/GERsorge.htm'),
    ('Japan Times (2000-09-26): Stalin felt Sorge was a Nazi spy in 1938, says KGB agent', 'https://japantimes.co.jp/news/2000/09/26/national/stalin-felt-sorge-was-nazi-spy-in-1938-kgb-agent'),
    ('TASS (2020-10-07): Putin on Sorge', 'https://tass.com/politics/1209491'),
    ('Meduza (2020-10-07): The joys of grandparenthood', 'https://meduza.io/en/feature/2020/10/07/the-joys-of-grandparenthood'),
    ('PRESIDENT Online: Putin and Sorge', 'https://president.jp/articles/-/89639'),
    ('Report.az (2022): Lavrov says Sorge may be reburied in Russia', 'https://report.az/en/region/lavrov-soviet-intelligence-officer-richard-sorge-may-be-reburied-in-russia/'),
    ('Operation Barbarossa: the Siberian divisions and the battle for Moscow in 1941-42', 'https://www.operationbarbarossa.net/the-siberian-divisions-and-the-battle-for-moscow-in-1941-42/'),
    ("RealClearHistory (2017): The myth of Stalin's Siberian divisions", 'https://www.realclearhistory.com/2017/06/22/myth_of_stalin039s_039siberian_divisions039_2685.html'),
    ('Vokrug Sveta: Sorge and the Soviet silence', 'https://www.vokrugsveta.ru/telegraph/history/1252/'),
    ('Kommersant: Sorge', 'https://www.kommersant.ru/doc/16123'),
    ('Rambler: How Soviet intelligence officer Richard Sorge was executed', 'https://news.rambler.ru/other/40978393-kak-kaznili-sovetskogo-razvedchika-riharda-zorge/'),
    ("Radio Svoboda: why the case of Sorge's wife is still classified", 'https://www.svoboda.org/a/pochemu-delo-zheny-riharda-zorge-do-sih-por-zasekrecheno-/30256306.html'),
    ('Gazeta.ru (2021-10-18): Sorge', 'https://www.gazeta.ru/science/2021/10/18_a_14104111.shtml'),
    ('Komsomolskaya Pravda: Sorge', 'https://www.kp.ru/daily/22669.5/13181/'),
    ("Rambler Weekend: the fate of Sorge's wife", 'https://weekend.rambler.ru/other/42689327-rabotala-na-zavode-umerla-v-tyurme-sudba-zheny-riharda-zorge'),
    ('24SMI: the private life of Richard Sorge', 'https://24smi.org/article/305140-lichnaia-zhizn-tainogo-agenta-tri-suprugi-rikharda.html'),
    ('Voenno-promyshlennyi kurier (VPK): Sorge', 'https://vpk-news.ru/articles/50562'),
    ('Nezavisimoe voennoe obozrenie (NVO, 2018-11-02): Sorge', 'https://nvo.ng.ru/history/2018-11-02/1_1020_zorge.html'),
    ('E. A. Gorbunov, research chapter on Sorge (militera.lib.ru)', 'http://militera.lib.ru/research/gorbunov_ea/05.html'),
    ('Substack: The silence of Moscow, Richard Sorge', 'https://drmdrak.substack.com/p/the-silence-of-moscow-richard-sorge'),
    ('The Chekist Monitor (2024-05-29)', 'https://thechekistmonitor.blogspot.com/2024_05_29_archive.html'),
    ('John Helmer: Richard Sorge survives new British assassination attempt', 'https://johnhelmer.net/richard-sorge-survives-new-british-assassination-attempt/'),
    ('Showa-g: Ozaki Hotsumi', 'https://showa-g.org/men/view/424'),
    ('Wikipedia: Hotsumi Ozaki (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Hotsumi_Ozaki'),
    ('Wikipedia (ja): 尾崎秀実 (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/尾崎秀実'),
    ("Wikipedia: 愛情はふる星のごとく (Ozaki's prison letters)", 'https://en.wikipedia.org/wiki/愛情はふる星のごとく'),
    ('note.com: 尾﨑秀実氏の愛情は、ふる星のごとくに', 'https://note.com/gayuko_lion123/n/n4597c098efd5'),
    ('Wikipedia (ja): 石井花子 (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/石井花子'),
    ('Seesaa blog: Ishii Hanako', 'https://zassha.seesaa.net/article/376764571.html'),
    ('tsubuyaki3578: article on Ishii Hanako and Sorge', 'https://tsubuyaki3578.com/article/202005article_67.html'),
    ('Wikipedia (ja): 宮城与徳 (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/宮城与徳'),
    ('Wikipedia: Yotoku Miyagi (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Yotoku_Miyagi'),
    ('Wikipedia (ja): ブランコ・ド・ヴーケリッチ (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/ブランコ・ド・ヴーケリッチ'),
    ('Wikipedia (ja): マックス・クラウゼン (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/マックス・クラウゼン'),
    ('Wikipedia: Max Christiansen-Clausen (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Max_Christiansen-Clausen'),
    ('Wikipedia (de): Max Christiansen-Clausen (overview, cross-checked)', 'https://de.wikipedia.org/wiki/Max_Christiansen-Clausen'),
    ('Runde Ecke Leipzig: Max Christiansen-Clausen', 'https://www.runde-ecke-leipzig.de/sammlung/pop_zusatz.php?w=w00116'),
    ('Wikipedia: Eugen Ott (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Eugen_Ott_(ambassador)'),
    ('Wikipedia (ja): オイゲン・オット (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/オイゲン・オット'),
    ('Deutsche Biographie: Eugen Ott', 'https://www.deutsche-biographie.de/124745792.html'),
    ('Wikipedia: Agnes Smedley (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Agnes_Smedley'),
    ('Wikipedia: Friedrich Adolf Sorge (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Friedrich_Adolf_Sorge'),
    ('Wikipedia: Yan Karlovich Berzin (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Yan_Karlovich_Berzin'),
    ('Wikipedia: Ivan Proskurov (overview, cross-checked)', 'https://en.wikipedia.org/wiki/Ivan_Proskurov'),
    ('Wikipedia (ru): Урицкий, Семён Петрович (overview, cross-checked)', 'https://ru.wikipedia.org/wiki/Урицкий'),
    ('Wikipedia (ja): 吉河光貞 (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/吉河光貞'),
    ('Wikipedia (ja): 川合貞吉 (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/川合貞吉'),
    ('Wikipedia (ja): 伊藤律 (overview, cross-checked)', 'https://ja.wikipedia.org/wiki/伊藤律'),
    ('Wikipedia: Who Are You (1961 film)', 'https://en.wikipedia.org/wiki/Who_Are_You'),
    ("Chikyuza (地球座): series on Ozaki's arrest", 'https://chikyuza.net/'),
    ('Hatena blog (grammargopher): translation on the Sorge incident', 'https://grammargopher.hatenablog.com/entry/2020/08/13/205425'),
    ("Bunshun Books: on Sorge's prison notes", 'https://books.bunshun.jp/articles/-/9500'),
    ('Brunch (Korean blog): Ozaki and Sorge letters', 'https://brunch.co.kr/@@grYu/58'),
    ('Weblio: 「ゾルゲ事件発覚の端緒」説について', 'https://www.weblio.jp/content/「ゾルゲ事件発覚の端緒」説について'),
    ('Sputnik Japan (2019-04-19): Sorge', 'https://sputniknews.jp/20190419/6152377.html'),
    ('Britannica Kids: Richard Sorge', 'https://kids.britannica.com/students/article/Sorge-Richard/313614'),
    ('Military History Wiki: Richard Sorge', 'https://military-history.fandom.com/wiki/Richard_Sorge'),
  ],
  'prod': [
    'Korean narration: AI voice; English subtitles translated by Jinju Archive',
    'Stock footage: illustrative only, does not show the actual events',
    'Music: "Lightless Dawn" by Kevin MacLeod (<a href="https://incompetech.com">incompetech.com</a>), licensed under <a href="http://creativecommons.org/licenses/by/4.0/">Creative Commons: By Attribution 4.0</a>',
    'Maps, timelines and title cards: made by Jinju Archive',
  ],
}

def episode(ep):
    rows = []
    for c in (json.load(open(ep['commons'])) if 'commons' in ep else []):
        f = c['file']; lic, credit, title = c['license'], c['artist'] or c['credit'], 'File:' + f
        if f in ep['fill']: lic, credit, title = ep['fill'][f]
        url = 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(title.replace(' ', '_'))
        rows.append(f'<tr><td>{E(ep["what"].get(f, f))}</td><td>{E(lic)}</td><td>{E(credit)}</td><td class="f"><a href="{url}">{E(title[5:])}</a></td></tr>')
    for what, lic, credit, url in ep.get('visuals', []):
        name = urllib.parse.unquote(url.split('File:')[1]).replace('_', ' ') if 'File:' in url else url.split('/')[2]
        rows.append(f'<tr><td>{E(what)}</td><td>{E(lic)}</td><td>{E(credit)}</td><td class="f"><a href="{E(url)}">{E(name)}</a></td></tr>')
    for what, lic, url in ep.get('other', []):
        rows.append(f'<tr><td>{E(what)}</td><td>{E(lic)}</td><td></td><td class="f"><a href="{url}">{E(url.split("/")[2])}</a></td></tr>')
    facts = ''.join(f'<li><a href="{u}">{E(t)}</a></li>' for t, u in ep['facts'])
    prod = ''.join(f'<li>{p}</li>' for p in ep.get('prod', GSK_PROD))
    body = (f'<h2>Photos, documents and footage</h2><p class="note">{E(ep.get("note", GSK_NOTE))}</p>'
            f'<table><thead><tr><th>Shown</th><th>Licence</th><th>Author / source</th><th>Source page</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'
            f'<h2>Fact sources</h2><p class="note">Facts in the narration were cross-checked against at least two sources wherever possible; a few details rest on a single report. Where sources disagree, the narration uses the safer wording.</p><ul>{facts}</ul>'
            f'<h2>Production</h2><ul>{prod}</ul>')
    os.makedirs(ep['slug'], exist_ok=True)
    open(os.path.join(ep['slug'], 'index.html'), 'w', encoding='utf-8').write(
        page(f'{ep["no"]} {ep["title"]}', 'JINJU ARCHIVE · SOURCES', f'{ep["ko"]} · 출처와 자료 목록', body))
    return f'<li><a href="{ep["slug"]}/">{E(ep["no"])} {E(ep["title"])}</a> · {E(ep["ko"])}</li>'

items = ''.join(episode(ep) for ep in (GSK, PH, HS, ET, AZ, KP, SG))
open('index.html', 'w', encoding='utf-8').write(page('Jinju Archive', 'SOURCES', '진주 아카이브 영상의 출처와 자료 목록',
    f'<h2>Episodes</h2><ul>{items}</ul><p class="note">Each page lists the photos, documents, footage and articles used in that video.</p>'))
print('built')
