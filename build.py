#!/usr/bin/env python3
"""Build the out-now-what mock site: front door, plan, questions, misdemeanor page.

    python3 build.py --out .          # build the pages where this file lives
    python3 build.py --out ~/mock/outnowwhat.com

Plain words. Short lines. Written for someone who is 21 and got arrested.
Not legal advice.
"""
import argparse, os, re, shutil, sys
from qa_data import QA

HERE = os.path.dirname(os.path.abspath(__file__))
CSS = open(os.path.join(HERE, "skin.css"), encoding="utf-8").read()

FREE = '<a href="https://freebuff.com">Freebuff</a>'

# One plain sentence per page. The meta description, the og:description and the
# twitter:description all come from here, so the five pages cannot drift apart.
DESC = {
    "index.html": "Free, phone-only steps for the first days after an arrest: what paper to ask for, in what order, and what to read before you answer anyone.",
    "route.html": "Six steps in order for the first days out on bail: ask for every page, scan it, put it in Freebuff, and know the fast deal when it comes.",
    "qa.html": "Short answers to the questions people actually ask after an arrest - court dates, the offer, work, money and family - in plain words.",
    "misdemeanor.html": "What changes when the case is a misdemeanor: no preliminary hearing, an offer that comes early, and what it still costs after court.",
    "log.html": "How this site was made, in order, from the chat that built it: what was asked for, and what changed in the pages.",
}

# name, slug, one-line route, plain detail, time you have, rule to quote

HUB = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Out. Now what.</title>
<style></style></head><body><div class="wrap">
<h1>You kept your mouth shut. You didn't fight. Now you're out on bail.</h1>
<p class="big" style="color:var(--gold);margin:0 0 12px"><a href="https://freebuff.com">Freebuff</a> is a free AI agent that works. Freebuff helped me, big time.</p>
<p class="lede">That part is finished. That night is history. Nothing you do today changes it. This page is only about what happens from here. Out does not mean over. It means the clock started.</p>

<figure>
  <img src="img/courthouse.jpg" alt="Courthouse steps at night, one light over the door" loading="lazy">
  <figcaption>The building is open. The paper is free. Go ask for it.</figcaption>
</figure>

<div class="box warn">
  <p class="big" style="margin:0"><strong>Small bail? No bail at all?</strong> Then you really need to read this.</p>
  <p style="margin:8px 0 0" class="small">Easy bail does not mean a small case. It means the judge thinks you will come back to court. The charges can be as serious as anyone else's. Most people read nothing, then take the first deal they hear. Do not be that person.</p>
</div>

<p><a class="pill" href="misdemeanor.html">Misdemeanor only? Click here</a> <a class="pill" href="qa.html">Questions</a> <a class="pill" href="route.html">The plan</a> <a class="pill" href="log.html">If you want to know how it was made</a></p>

<div class="box rule">
  <h2 style="margin-top:0">What is Freebuff?</h2>
  <p><a href="https://freebuff.com">Freebuff</a> is a free AI agent that works. Agent, not a chat toy: you hand Freebuff the file and Freebuff opens it, reads the pages, checks the dates and does the work. Android and iPhone. No computer needed. Free to download.</p>
  <p>You give Freebuff the police report, the charge sheet, the paper from your court date. Freebuff reads them and tells you what they say, what is missing, and what to ask for next.</p>
  <p><strong>Pick code mode.</strong> Code mode opens the file. The plain chat mode just talks.</p>
  <p class="small" style="margin-bottom:0">Freebuff is a tool, not a lawyer. Freebuff does not go to court for you and does not know your judge. Freebuff reads fast and never gets tired, and that is what you need at 1am.</p>
</div>

<div class="box rule">
  <h2 style="margin-top:0">Three things. Right now.</h2>
  <ol class="big" style="margin-bottom:4px">
    <li><strong>Keep your mouth shut.</strong> Cops. The DA. Anybody who asks about it. Your phone. Your posts. All of it.</li>
    <li><strong>Ask for the paper today.</strong> Every page they have about you. Most of it is free.</li>
    <li><strong>Read it tonight.</strong> Scan it. Put it in the app in <strong>code mode</strong>, so Freebuff opens the file. Know what they have.</li>
  </ol>
</div>

<h2>Why the paper matters more than a speech</h2>
<p class="big">A lawyer who read your file beats a clever speech. You can read your file tonight.</p>
<p>Knowing what you are doing shows. Judges see it. DAs see it. The ones who show up knowing their own case get better offers than the ones who show up hoping.</p>
<p>A public defender is free. Take one. But a busy office may not open your file until the morning of the hearing. That morning is where people take bad deals. If you already read it, you are not that person.</p>

<h2>All 50 states are different.</h2>
<p class="big">The rules change at the state line. What to ask for does not.</p>
<p>Ask Freebuff, in your own words: <em>I am out on bail in [your state], charged with [the charge]. What do I ask the clerk for, and what is my deadline?</em> Freebuff tells you what to ask for, what the date is, and which page of your own paper matters. Plain words.</p>
<p class="small">Freebuff is a tool, not a lawyer. But knowing what to ask for is the part most people never get.</p>

<div class="box warn">
  <p class="big" style="margin-top:0"><strong>Two things that will cost you.</strong></p>
  <p><strong>Talking.</strong> One text or one post about the case can turn into a new charge. It happens every day. Talk to your lawyer. Nobody else.</p>
  <p><strong>Missing a date.</strong> Bench warrant. Bail gone. Back inside. Put every date in your phone right now.</p>
</div>

<h2>What this is</h2>
<p>Short pages. Free to read. No sign up. Not legal advice. Not a lawyer. Just the paper you can ask for, and the order to ask in.</p>

<footer><a href="qa.html">Questions</a> · <a href="route.html">The plan</a> · <a href="log.html">If you want to know how it was made</a></footer>
</div></body></html>
"""

ROUTEPAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The plan — Out. Now what.</title>
<style></style></head><body><div class="wrap">
<p class="kicker">Out now what · the plan</p>
<h1>Six steps. Phone only. No computer.</h1>
<p class="lede">Do them in this order. Each one takes minutes. None of them cost money.</p>

<p><a class="pill" href="misdemeanor.html">Misdemeanor only? Click here</a> <a class="pill" href="index.html">Start here</a> <a class="pill" href="qa.html">Questions</a> <a class="pill" href="log.html">If you want to know how it was made</a></p>

<div class="box warn">
  <h2 style="margin-top:0">The DA might not have had probable cause</h2>
  <p class="big">They usually don't.</p>
  <p>Probable cause is not a feeling. Somebody has to write down what they saw. Read the report for what the officer says he saw with his own eyes, and the exact time. Not what someone told him later. Not what he guessed.</p>
  <p>If the report reads thin — no time, no place, no reason, no warrant — say it out loud and write it down. Then ask Freebuff: does this report show probable cause, and what is missing.</p>
  <p>No probable cause and the evidence can be thrown out. That is a motion to suppress, and it can end a case without a trial. Your lawyer files it. Ask for it by name.</p>
  <p class="small" style="margin-bottom:0">Same for a search. No warrant, no consent, no plain view, and the stop itself has to hold up. That is where these cases break.</p>
</div>

<h2>1 · Ask for every page</h2>
<p><strong>Now. Not at your next court date.</strong> Go to the clerk today, or the first morning the window is open. Ask for: the charge sheet, the paper from your last date, the release paper, and blank subpoenas. Blank subpoenas are free where the court hands them to you — ask at the window whether they do.</p>
<p>Then write the DA one short letter. Same day. Ask for the police report and everything they have. Keep a copy.</p>

<div class="box rule">
  <h2 style="margin-top:0">Sample letter to the DA</h2>
  <p class="small">Fill the brackets. Sign it. Mail it, or hand it in at the DA window and ask them to date-stamp your copy. Keep that copy.</p>
  <pre style="white-space:pre-wrap;word-break:break-word;font-family:ui-monospace,'Courier New',monospace;font-size:12.5px;line-height:1.55;margin:0">[Your name]
[Your address]
[Your phone]
[Today's date]

Office of the District Attorney
[County]
[Address if you have it]

Re: [Your name], date of birth [date], case number [number if you have one]

Dear Sir or Madam:

I am the defendant in the above case. Please send me copies of the following, and tell me the cost of any pages I have to pay for:

1. The police report, and every supplement to it.
2. All body camera and in-car video, complete and unedited.
3. The 911 call, the radio traffic, and the dispatch log.
4. Every photograph taken, and the property list for anything seized from me.
5. All medical, lab, and breath or blood test records.
6. Any search warrant, and the list of what was taken under it.
7. Any statement I made, written or recorded, and any statement by a witness you plan to call.
8. The record you plan to use against me at trial.

Please tell me in writing if any of this will not be provided, and why.

Sincerely,

[sign here]
[Your name]
[Your phone]</pre>
</div>

<p><strong><a href="https://freebuff.com">Freebuff</a> can write this one for you.</strong> Give Freebuff your charge, your county, and your dates. Ask: <em>write my letter to the DA asking for the police report and all the evidence.</em> Freebuff can fill the brackets and make the list fit your charge. Print it, sign it, keep a copy of what you sent.</p>

<figure>
  <img src="img/paper.jpg" alt="A stack of police paperwork on a table, redaction bars, a pen beside it" loading="lazy">
  <figcaption>That stack is yours. It is free, and most people never ask.</figcaption>
</figure>

<h2>2 · Scan it with OneDrive</h2>
<p>Use OneDrive on your phone. It is free and it is probably already on the phone.</p>
<ol>
  <li>Open OneDrive. Tap <strong>+</strong> at the bottom. Tap <strong>Scan</strong>.</li>
  <li>Pick <strong>Document</strong>.</li>
  <li>Take the page. Tap <strong>Add</strong> for the next page. Do the whole stack into one file.</li>
  <li>Drag the corners to the edges of the page.</li>
  <li>Tap <strong>Done</strong>. Type a name like <code>2026-12-04 police report</code>. Pick the folder. Tap <strong>Save</strong>.</li>
</ol>
<p>It saves a PDF. It does not keep a copy on your phone. Download it if you need it with no signal.</p>

<h2>3 · Put it in the Freebuff app</h2>
<p>Android or iPhone. Same phone. No computer needed.</p>
<ol>
  <li>Open <a href="https://freebuff.com">Freebuff</a>. Start a chat in <strong>code mode</strong> — the one that opens files.</li>
  <li>Tap the paperclip or <strong>+</strong>. Pick the PDF. If Freebuff cannot see OneDrive, download the PDF first, then attach it from Downloads. Or use OneDrive's <strong>Share</strong> and send it straight to Freebuff.</li>
  <li>Type one line: <em>Read this. Tell me what it says, what is missing, and what I should ask for next.</em> Freebuff is a free AI agent: Freebuff opens the file, not just talks about it.</li>
</ol>

<h2>4 · Ask Freebuff real questions</h2>
<p><strong>Make sure you are in code mode first.</strong> Code mode opens the file and reads it page by page. The chat-only mode will talk around your paper instead of reading it.</p>
<p>Then ask about <em>your</em> paper, not about crime in general. Put your state and your dates in every question. This is the part that works: Freebuff is a free AI agent, so Freebuff reads the pages and writes the letter instead of guessing at them.</p>
<ul>
  <li>What do they have to prove? Which part has no paper behind it?</li>
  <li>What is in the report that I did not get?</li>
  <li>Write the letter asking for those pages. Date it today.</li>
  <li>What is my deadline? Count it in court days.</li>
  <li>Where do my own words show up?</li>
</ul>

<h2>5 · Watch for the fast deal</h2>
<p>A DA with a full calendar will offer to drop it to a misdemeanor if you plead today. Sometimes that is the right call. Usually it is not, until you know what the paper says.</p>
<p>Before you say yes, ask: what exactly am I pleading to, what does it cost me after court, and what would they have to prove if I said no?</p>
<p>It can cost you: a gun, a job, a license, custody, immigration. A misdemeanor is not nothing.</p>

<h2>6 · Keep your own list</h2>
<p>One page. Every date. Arrest. Court. Each letter you sent. Each page you got. Each offer you were given. Nobody else will make this list for you.</p>
<p>That list is how you show you know what you are doing.</p>

<div class="box warn">
  <p class="big" style="margin-top:0"><strong>What this is not.</strong></p>
  <p>A public defender is a real lawyer and is free. Take one. This plan does not replace that. It just means you walk in having read your own file, instead of hearing it for the first time from the DA.</p>
  <p class="small" style="margin-bottom:0">Not legal advice. A police report has names, addresses and allegations in it. Think before you upload it. Delete it when the case is done.</p>
</div>

<footer><a href="index.html">Start here</a> · <a href="qa.html">Questions</a> · <a href="log.html">If you want to know how it was made</a></footer>
</div></body></html>
"""







MISD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Misdemeanor only — Out. Now what.</title>
<style></style></head><body><div class="wrap">
<p class="kicker">Out now what · misdemeanor only</p>
<h1>Misdemeanor only? Start here.</h1>
<p class="big" style="color:var(--gold);margin:0 0 12px"><a href="https://freebuff.com">Freebuff</a> is a free AI agent that works. Freebuff helped me, big time.</p>
<p class="lede">No hearing before trial. That is a felony thing. Your case just goes from date to date until you plead or set it for trial.</p>

<figure>
  <img src="img/letter.jpg" alt="A printed letter on a table with a pen and an envelope" loading="lazy">
  <figcaption>One dated letter. That is the whole job today.</figcaption>
</figure>

<p><a class="pill" href="index.html">Start here</a> <a class="pill" href="qa.html">Questions</a> <a class="pill" href="route.html">The plan</a> <a class="pill" href="log.html">If you want to know how it was made</a></p>

<div class="box rule">
  <h2 style="margin-top:0">What that means for you</h2>
  <p>No preliminary hearing. No grand jury. Nobody has to show a judge probable cause first.</p>
  <p>So the first real fight is not a hearing. It is the offer, and it comes early because misdemeanor calendars move fast.</p>
  <p class="small" style="margin-bottom:0"><strong>Ask the clerk:</strong> what is my last day, and what is my next date. Write both down.</p>
</div>

<h2>Ask for the same paper</h2>
<p>The clerk: the charge sheet, the paper from your court dates, blank subpoenas. Free.</p>
<p>The DA, by letter, dated: the police report and everything they have. The sample letter is on <a href="route.html">the plan page</a>. Freebuff can fill it in for you — give Freebuff your charge and your dates.</p>
<ul>
  <li><strong>Body cam.</strong> The whole video, not a clip.</li>
  <li><strong>911 call and dispatch log.</strong></li>
  <li><strong>Photos and the property list.</strong> Ask what they did <em>not</em> photograph.</li>
  <li><strong>Medical records,</strong> if anybody claims an injury.</li>
  <li><strong>Your own record.</strong> Rap sheet and mugshot from the ID office.</li>
</ul>

<h2>Do this today</h2>
<ol>
  <li>Write down every date. Arrest. Last court date. Next date. Your last day.</li>
  <li>Ask the clerk for the charge sheet and blank subpoenas.</li>
  <li>Send the DA one short letter asking for the report.</li>
  <li>Scan every page with OneDrive. Same day.</li>
  <li>Put the PDF in the Freebuff app. Ask what is missing.</li>
</ol>

<h2>The offer will come fast</h2>
<p>Usually at the first or second date. Sometimes in the hallway.</p>
<p>Before you say yes, ask three things: what exactly am I pleading to, what does it cost me after court, and what would they have to prove if I said no.</p>
<p>Ask for the police report before you answer. If they will not give it, say so on the record.</p>

<h2>What a misdemeanor still costs</h2>
<ul>
  <li>A record that shows up on every background check.</li>
  <li>Some jobs and some licenses.</li>
  <li>A gun, if it is a domestic violence charge.</li>
  <li>Immigration status, sometimes forever.</li>
  <li>Custody and family court.</li>
  <li>Classes, fines, probation, and days off work.</li>
</ul>
<p class="small">Small charge is not the same as small problem.</p>

<div class="box warn">
  <p class="big" style="margin-top:0"><strong>Don't do this.</strong></p>
  <ul style="margin-bottom:0">
    <li>Don't talk about the case to anybody but your lawyer.</li>
    <li>Don't miss a date. A warrant comes fast on a misdemeanor.</li>
    <li>Don't sign a time waiver until someone says the exact date you are giving up.</li>
    <li>Don't take the first offer because it is fast.</li>
  </ul>
</div>

<footer>Plain words, not legal advice. Not a lawyer. Rules change by state. Ask the clerk to confirm the date. <a href="index.html">Start here</a> · <a href="qa.html">Questions</a> · <a href="log.html">If you want to know how it was made</a></footer>
</div></body></html>
"""

def qa_page():
    total = sum(len(items) for _, items in QA)
    parts = ['<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n'
             '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
             '<title>Questions — Out. Now what.</title>\n<style></style></head><body><div class="wrap">\n'
             '<p class="kicker">Out now what · questions</p>\n',
             ('<h1>%d questions. Short answers.</h1>\n' % total),
             '<p class="lede">You are already out. That night is done. This page is only what comes next. Short answers, plain words. Not legal advice.</p>\n'
             '<p><a class="pill" href="misdemeanor.html">Misdemeanor only? Click here</a> '
             '<a class="pill" href="index.html">Start here</a> <a class="pill" href="route.html">The plan</a>'
             '<a class="pill" href="log.html">If you want to know how it was made</a></p>\n'
             '<div class="box warn"><p class="big" style="margin:0"><strong>Read this first.</strong> '
             'None of this is advice from a lawyer. Rules change by state. Ask Freebuff what your state needs, or ask the clerk. '
             '<a href="https://freebuff.com">Freebuff</a> is a free AI agent that works. Freebuff helped me, big time. '
             'Small bail, or no bail at all? Then you need this page more than anyone — easy bail is not a small case. '
             'When in doubt, ask <a href="https://freebuff.com">Freebuff</a>.</p></div>\n'
             '<div class="box"><p class="small" style="margin:0 0 6px"><strong>Jump to:</strong></p><div class="toc">']
    for sec, _ in QA:
        anchor = sec.lower().replace(" ", "-").replace(",", "")
        parts.append('<a href="#%s">%s</a>' % (anchor, sec.title()))
    parts.append('</div></div>\n')

    # these three groups depend on the charge, the county and the dates, so the
    # answer to every one of them is the same: ask Freebuff with your own paper.
    ASK = ('THE DEAL', 'AFTER IT ENDS', 'MONEY, WORK, FAMILY')

    n = 0
    for sec, items in QA:
        anchor = sec.lower().replace(" ", "-").replace(",", "")
        parts.append('<h2 id="%s">%s</h2>\n' % (anchor, sec))
        ask = sec in ASK
        if ask:
            parts.append('<div class="box rule"><p class="big" style="margin:0"><strong>Ask '
                         '<a href="https://freebuff.com">Freebuff</a>.</strong> Every answer below '
                         'was created by Freebuff. Freebuff is the one holding your paper.</p></div>\n')
        for q, a in items:
            n += 1
            if ask:
                a = a + ' <strong>Ask Freebuff.</strong>'
            parts.append('<h3><span>Q.</span> %s</h3>\n<p>%s</p>\n' % (q, a))
    parts.append('<footer><a href="index.html">Start here</a> · <a href="route.html">The plan</a> · '
                 '<a href="log.html">If you want to know how it was made</a></footer>\n')
    parts.append('</div></body></html>\n')
    return "".join(parts), n


def skin(html):
    """Replace the page's own <style> block with the current skin."""
    return re.sub(r"<style>.*?</style>", lambda m: "<style>" + CSS + "</style>",
                  html, count=1, flags=re.S)


def linkify(html):
    """Every plain mention of Freebuff becomes a link. Existing links stay put."""
    keep = "\x00FB\x00"
    html = html.replace(FREE, keep)
    styles = []

    def stash(m):
        styles.append(m.group(0))
        return "\x00S%d\x00" % (len(styles) - 1)

    html = re.sub(r"<style>.*?</style>", stash, html, flags=re.S)
    out, i = [], 0
    for m in re.finditer(r"<[^>]*>", html):
        out.append(re.sub(r"\bFreebuff\b", FREE, html[i:m.start()]))
        out.append(m.group(0))
        i = m.end()
    out.append(re.sub(r"\bFreebuff\b", FREE, html[i:]))
    html = "".join(out).replace(keep, FREE)
    return re.sub(r"\x00S(\d+)\x00", lambda m: styles[int(m.group(1))], html)


def head_meta(desc, title, slug):
    esc = lambda s: s.replace("&", "&amp;").replace('"', "&quot;")
    d, t = esc(desc), esc(title)
    return "\n".join([
        "<!-- head-meta -->",
        '<meta name="description" content="%s">' % d,
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">',
        '<meta property="og:type" content="website">',
        '<meta property="og:title" content="%s">' % t,
        '<meta property="og:description" content="%s">' % d,
        '<meta property="og:image" content="social-card.png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:url" content="%s">' % esc(slug),
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="%s">' % t,
        '<meta name="twitter:description" content="%s">' % d,
        '<meta name="twitter:image" content="social-card.png">',
        "<!-- /head-meta -->",
    ])


def decorate(html, slug):
    """Put the description, icon and social tags into the head, once."""
    m = re.search(r"<title>(.*?)</title>", html, flags=re.S)
    title = (m.group(1).strip() if m else "Out. Now what.")
    block = head_meta(DESC.get(slug, ""), title, slug)
    if "<!-- head-meta -->" in html:
        return re.sub(r"<!-- head-meta -->.*?<!-- /head-meta -->",
                      lambda _: block, html, count=1, flags=re.S)
    return html.replace("</head>", block + "\n</head>", 1)


def finish(html, slug):
    return linkify(decorate(skin(html), slug))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    root = os.path.expanduser(a.out)
    sd = os.path.join(root, "states")
    if os.path.isdir(sd):
        shutil.rmtree(sd)
    def write(name, html):
        with open(os.path.join(root, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(finish(html, name))

    write("index.html", HUB)
    write("route.html", ROUTEPAGE)
    write("misdemeanor.html", MISD)
    qa_html, n = qa_page()
    write("qa.html", qa_html)

    # the log is written by hand, not generated. Read the source and build the
    # page from it like the rest, so the source is never rewritten in place.
    lp = os.path.join(HERE, "log-source.html")
    if os.path.exists(lp):
        with open(lp, encoding="utf-8") as f:
            write("log.html", f.read())

    # the icon and the social card travel with the build, so a deploy cannot
    # leave a page pointing at a file that is not there
    for asset in ("favicon.svg", "social-card.png"):
        ap = os.path.join(HERE, asset)
        dest = os.path.join(root, asset)
        if os.path.exists(ap) and os.path.abspath(ap) != os.path.abspath(dest):
            shutil.copyfile(ap, dest)

    print("questions:", n)


if __name__ == "__main__":
    main()
