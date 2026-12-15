import html, re, pathlib
src = pathlib.Path('../index.html').read_text()
LOGO = re.search(r'<svg class="logo".*?</svg>', src, re.S).group(0)
CSS = """
:root{--ink:#1a1817;--mute:#56615f;--line:#dbe4e5;--soft:#f2f7f7;--ac:%(ac)s;--deep:%(deep)s;--tint:%(tint)s}
*{box-sizing:border-box;min-width:0}html{-webkit-text-size-adjust:100%%}
body{margin:0;font-family:'Libre Franklin',system-ui,-apple-system,Segoe UI,Arial,sans-serif;color:var(--ink);background:#fff;font-size:17px;line-height:1.55}
a{color:var(--ac)}.wrap{max-width:1060px;margin:0 auto;padding:0 max(4vw,18px)}
header.top{background:var(--deep);color:#fff}
header.top .wrap{display:flex;flex-wrap:wrap;align-items:center;gap:8px 22px;padding-top:12px;padding-bottom:12px}
.brand{display:inline-flex;align-items:center;gap:8px;font-weight:800;font-size:20px;color:#fff;text-decoration:none;letter-spacing:-.01em}
nav{display:flex;flex-wrap:wrap;gap:4px 6px;margin-left:auto}
nav a{color:#fff;text-decoration:none;font-weight:600;font-size:15px;padding:8px 12px;border-radius:8px;opacity:.82}
nav a[aria-current]{background:rgba(255,255,255,.16);opacity:1}nav a:hover{opacity:1}
.hero{background:var(--tint);border-bottom:1px solid var(--line)}
.hero .wrap{padding-top:56px;padding-bottom:52px}
.eyebrow{font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--ac);margin:0 0 10px}
h1{font-size:clamp(32px,5vw,50px);line-height:1.08;letter-spacing:-.02em;margin:0 0 16px;max-width:20ch;text-wrap:balance}
.lede{font-size:clamp(18px,2.1vw,21px);max-width:60ch;margin:0 0 26px;color:#2b3433}
.cta{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:10px 22px;border-radius:10px;font-weight:700;font-size:16px;text-decoration:none;border:1.5px solid var(--ac);color:var(--ac);background:#fff}
.btn.p{background:var(--ac);color:#fff}.note{font-size:14px;color:var(--mute);margin:14px 0 0}
section{padding:48px 0}section+section{border-top:1px solid var(--line)}
h2{font-size:clamp(24px,3vw,30px);line-height:1.2;letter-spacing:-.01em;margin:0 0 8px}
.sub{color:var(--mute);margin:0 0 24px;max-width:64ch}
.grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(270px,1fr))}
.card{border:1px solid var(--line);border-top:5px solid var(--ac);border-radius:14px;padding:18px 20px;background:#fff}
.card h3{font-size:18px;margin:0 0 6px;line-height:1.3}.card p{margin:0;color:#2f3837;font-size:16px}
ol.steps{list-style:none;margin:0;padding:0;display:grid;gap:14px;counter-reset:s}
ol.steps li{counter-increment:s;display:grid;grid-template-columns:44px 1fr;gap:14px;align-items:start}
ol.steps li::before{content:counter(s);display:grid;place-items:center;width:44px;height:44px;border-radius:50%%;background:var(--ac);color:#fff;font-weight:800}
ol.steps b{display:block}ol.steps span{color:#2f3837}
.facts{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}
.fact{background:var(--soft);border-radius:14px;padding:18px 20px}.fact b{display:block;font-size:34px;line-height:1.1;letter-spacing:-.02em;color:var(--deep)}
.fact span{font-size:15px;color:#2f3837}
.honest{background:var(--soft);border-left:5px solid var(--ac);border-radius:10px;padding:18px 22px}
.honest h2{font-size:21px}.honest ul{margin:8px 0 0;padding-left:20px}.honest li{margin:4px 0}
.band{background:var(--deep);color:#fff}.band h2{color:#fff}.band p{max-width:60ch;margin:0 0 20px;opacity:.92}
.band .btn{border-color:#fff;color:#fff;background:transparent}.band .btn.p{background:#fff;color:var(--deep)}
.beta{margin:14px 0 0;font-size:15px;font-weight:600;color:var(--deep);max-width:60ch}.beta a{color:var(--deep)}
footer{padding:26px 0 40px;font-size:14px;color:var(--mute)}footer a{color:var(--mute)}
@media(max-width:600px){nav{margin-left:0}.hero .wrap{padding-top:36px;padding-bottom:36px}section{padding:36px 0}}
"""
NAV=[('funders','Funders'),('organisations','Organisations'),('founders','Founders')]
def page(slug,title,th,eyebrow,h1,lede,cta,cta_href,note,sec1,cards,how,facts,factsrc,honest,band_h,band_p,beta=''):
    e=html.escape
    nav=''.join(f'<a href="/{s}"{" aria-current=\"page\"" if s==slug else ""}>{n}</a>' for s,n in NAV)+'<a href="/">Prototype</a>'
    cardh=''.join(f'<div class="card"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a,b in cards)
    howh=''.join(f'<li><div><b>{e(a)}</b><span>{e(b)}</span></div></li>' for a,b in how)
    facth=''.join(f'<div class="fact"><b>{e(a)}</b><span>{e(b)}</span></div>' for a,b in facts)
    honh=''.join(f'<li>{e(x)}</li>' for x in honest)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(lede)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS % th}</style></head><body>
<header class="top"><div class="wrap"><a class="brand" href="/">{LOGO.replace('width="28" height="28"','width="30" height="30"')}FiftyFold</a><nav aria-label="Who it is for">{nav}</nav></div></header>
<main>
<div class="hero"><div class="wrap"><p class="eyebrow">{e(eyebrow)}</p><h1>{e(h1)}</h1><p class="lede">{e(lede)}</p>
<div class="cta"><a class="btn p" href="{cta_href}">{e(cta)}</a><a class="btn" href="mailto:team@fiftyfold.app?subject=FiftyFold">Talk to us</a></div><p class="note">{e(note)}</p>{beta}</div></div>
<section><div class="wrap"><h2>{e(sec1[0])}</h2><p class="sub">{e(sec1[1])}</p><div class="grid">{cardh}</div></div></section>
<section><div class="wrap"><h2>How it works</h2><p class="sub"></p><ol class="steps">{howh}</ol></div></section>
<section><div class="wrap"><h2>Why this, why now</h2><p class="sub">{factsrc}</p><div class="facts">{facth}</div></div></section>
<section><div class="wrap"><div class="honest"><h2>What FiftyFold is today</h2><ul>{honh}</ul></div></div></section>
<section class="band"><div class="wrap"><h2>{e(band_h)}</h2><p>{e(band_p)}</p><div class="cta"><a class="btn p" href="{cta_href}">{e(cta)}</a><a class="btn" href="mailto:team@fiftyfold.app?subject=FiftyFold">Talk to us</a></div></div></section>
</main>
<footer><div class="wrap">FiftyFold is a scale-up grant planner by Juliane Fr&ouml;mmter and Melissa Pierce, first built for Mangrove&rsquo;s Grantmaking 50x. Grant figures come from our analysis of public data on <a href="https://app.grantmaking.ai/resources/api">grantmaking.ai</a> (CC BY-SA).</div></footer>
</body></html>"""
SRC='From our analysis of 3,119 public AI safety grants listed on grantmaking.ai.'
P={}
P['funders']=page('funders','FiftyFold for funders',dict(ac='#0f766e',deep='#0f2a2e',tint='#eef7f6'),
 'For funders','Decide a scaling grant in fewer hours',
 'Every organisation fills in the same plan, so you can compare requests from teams you don’t yet know and see what would slow each one down before the first call.',
 'See the funder view','/#requests','Opens the working prototype with six fictional organisations.',
 ('What you see','One plan per organisation, read three ways.'),
 [('Requests ranked side by side','Six scores, and you set how much each one counts. Every score stays visible, so the ranking supports your judgement and never replaces it.'),
  ('One screen per request','The scores, what could slow the organisation down, and suggested grant terms such as money for a hiring role.'),
  ('Flags from their own numbers','New engineers who won’t be up to speed until month twelve. A manager with room for one more person, given three.'),
  ('Questions for the call, drafted','Built from the gaps the applicant left open, so the first conversation starts where the plan stops.'),
  ('A record after the grant','They report against the same plan every quarter. At renewal you compare what was promised with what was delivered.'),
  ('Rules you can change','The cut-offs behind the flags are our starting guesses. You can see each one and set your own.')],
 [('The organisation does the thinking first','Which roles its goals need, how much bigger the grant makes it, and what would strain at that size.'),
  ('You read and compare','Requests arrive ranked, each with a one-page summary and its flags.'),
  ('You decide, then follow progress','Shortlist or decline, keep your notes, and check each quarterly update against the plan.')],
 [('28','of 3,119 public AI safety grants were $1 million or more and at least four times the organisation’s largest earlier grant.'),
  ('23','of those 28 were made by one funder, Coefficient Giving. Almost nobody else has practice at this decision.'),
  ('25%','fewer grantmaker hours per case is our pilot target. If hours don’t drop, it shouldn’t continue in this form.')],SRC,
 ['A working prototype. The six organisations in it are fictional.','Untested with grantmakers. We have not seen a funder’s process from the inside and want to be told where we are wrong.','The scores and cut-offs are our own first guesses, shown openly.'],
 'We’re looking for one funder to pilot it','Four months, five organisations, and two or three of your grantmakers. We measure hours, calls, and days per case against your recent scaling grants.')
P['organisations']=page('organisations','FiftyFold for funded organisations',dict(ac='#4338ca',deep='#231c6b',tint='#f1f0fd'),
 'For funded organisations','Turn your goals into a scaling plan any funder can read',
 'You’ve delivered on smaller grants. FiftyFold helps you work out what a much larger one takes: which roles, how much bigger you get, and what would strain at that size.',
 'Start a plan','/#apply','Opens the working prototype. Nothing is sent to a funder.',
 ('What you work through','Eight sections. The sixth, how you envision scaling, is where most of the thinking happens.'),
 [('The roles your goals need','List them once, and see when each new person would be up to speed.'),
  ('How much bigger this grant makes you','In people and in money, worked out from your own budget and roles.'),
  ('What would strain at that size','Finance, payroll, contracts, managers, and hiring, each read against the size you are asking for.'),
  ('A Guide beside every page','Most researchers have never scaled an organisation on their own. The Guide points out what doesn’t line up, names its sources, and updates the plan when you confirm.'),
  ('What happens if AI changes','Say which goals survive each scenario, so a funder sees how you think about change.'),
  ('One plan, several funders','Preview exactly what each funder will see, then send it to the ones you choose.')],
 [('Fill in the plan','About a working day. Paste in what you have already written for other funders.'),
  ('Fix what the plan shows you','Mismatches between goals, roles, managers, and budget surface before a funder finds them.'),
  ('Send it, then report against it','Quarterly updates on the same plan become your track record for the next funder.')],
 [('28','of 3,119 public AI safety grants were $1 million or more and at least four times the organisation’s largest earlier grant.'),
  ('1×','A funder’s next grant to the same organisation was usually the same size as the last one.'),
  ('12–15','months for a new employee to reach full productivity, in general-employer research (SHRM 2018).')],SRC,
 ['A working prototype. Your plan is saved in your own browser and is not sent to any funder. When you ask the Guide a question, that part of your plan goes to the AI model to answer it.','No funder requires it yet. We are looking for a first funder to pilot it.','The Guide is an AI model with fixed instructions. It cannot see anything outside your plan and the sources listed on the Scoring page.'],
 'See what a larger grant would ask of you','Open the planner, load an example organisation, and look at the scaling step.')
P['founders']=page('founders','FiftyFold for founders',dict(ac='#c2410c',deep='#7c2d12',tint='#fdf1ea'),
 'For founders · preview','Get grant-ready before you ask',
 'New ideas often fail for fixable reasons. FiftyFold walks you through the questions a funder will ask and leaves you with a list of what to fix before you apply.',
 'Try the first-ask preview','/#first','About 20 minutes. Opens the working preview with our own pilot as the example. You will need the beta password.',
 ('What you leave with','A short list of fixes and a one-page plan you can send to any funder.'),
 [('The risk, and how your work lowers it','If we do this, then that changes, because of this. The link funders test first.'),
  ('Who is asking for it','Whether a lab, a researcher, or a funder wants this, or so far only you do.'),
  ('The basics','A legal home, someone doing the finances, a way to pay people.'),
  ('Which funders give first grants your size','Your ask set against first grants made since 2023, funder by funder.'),
  ('A Guide that asks, and doesn’t write','It finds the weakest link in your case and asks one question at a time. The case stays yours.'),
  ('The start of a track record','What you promise here is on file when you come back for a larger grant.')],
 [('Describe the risk and your first goal','One goal, with a number, a date, and a cost.'),
  ('Answer what a funder would ask','Evidence, other funders, earlier work, and the basics.'),
  ('Fix the list, then apply','You get the gaps in plain words and a one-page plan to copy.')],
 [('6 of 101','applications were funded in Meta Charity Funders’ first round. An unclear theory of change and going too big too early were common reasons for no.'),
  ('13%','of first grants since 2023 in public data were $150,000 or more.'),
  ('3','things to fix: what this page found when we ran FiftyFold’s own pilot through it.')],
 'From Meta Charity Funders’ published round summary and our analysis of grantmaking.ai data.',
 ['The first-ask preview works today. It is built from parts of the scale-up planner, and the wider tool for founders comes later.','It does not score or rank first asks, and it cannot tell you whether a funder will say yes.','Meta Charity Funders is one group of funders for a wider field than AI safety.'],
 'Find the gaps before a funder does','Twenty minutes now can save a round of applications.',
 beta='<p class="beta">Private beta: we&rsquo;re inviting a small group of founders. Write to <a href="mailto:team@fiftyfold.app?subject=FiftyFold%20private%20beta">team@fiftyfold.app</a> to join.</p>')
for k,v in P.items(): pathlib.Path(k+'.html').write_text(v)
print({k:len(v) for k,v in P.items()})
