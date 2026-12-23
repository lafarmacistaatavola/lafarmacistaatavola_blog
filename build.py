"""Costruisce il blog statico in docs/ (pubblicato da GitHub Pages).

Nuovo articolo: aggiungi contenuti/articoli/AAAA-MM-GG-<slug>.html (intestazione JSON in un commento,
poi il corpo) e lancia:  python build.py
Campi facoltativi: "updated", "controllato" (data in cui le fonti sono state ricontrollate),
"farmaci" (testo del riquadro "Se prendi un farmaco") e, solo per il formato "vero", "verdetto": vero|falso|dipende.
Uso solo la libreria standard di Python.
"""
import html, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
S = json.loads((ROOT / "contenuti/sito.json").read_text(encoding="utf8"))
AREE = {a[0]: a for a in S["aree"]}
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
e = html.escape
VERDETTI = {"vero": "Vero", "falso": "Falso", "dipende": "Dipende"}
FOTO = (ROOT / "assets/autrice.jpg").exists()  # la foto di Marianna: basta metterla lì, il resto si adegua
VER = __import__("time").strftime("%Y%m%d%H%M")  # cambia a ogni build: i browser riprendono CSS e JS nuovi


def data_it(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{'1°' if d == 1 else d} {MESI[m - 1]} {y}"


def leggi_articoli():
    posts = []
    for f in sorted((ROOT / "contenuti/articoli").glob("*.html")):
        m = re.match(r"<!--\s*(\{.*?\})\s*-->\s*(.*)", f.read_text(encoding="utf8"), re.S)
        if not m:
            raise SystemExit(f"{f.name}: manca l'intestazione JSON in un commento <!-- {{...}} -->")
        p = json.loads(m.group(1))
        for k in ("title", "sub", "excerpt", "area", "fmt", "cover", "date", "min"):
            if k not in p:
                raise SystemExit(f"{f.name}: manca il campo '{k}'")
        if p["area"] not in AREE or p["fmt"] not in S["formati"]:
            raise SystemExit(f"{f.name}: area o formato sconosciuti")
        if (p["fmt"] == "vero") != (p.get("verdetto") in VERDETTI):
            raise SystemExit(f"{f.name}: il formato 'vero' vuole \"verdetto\": vero, falso o dipende (e solo lui)")
        p["slug"] = f.stem[11:]
        p["body"] = m.group(2).strip()
        p.setdefault("updated", p["date"])
        p.setdefault("controllato", p["updated"])
        posts.append(p)
    return sorted(posts, key=lambda p: p["date"], reverse=True)


def fmt_badge(f):
    return f'<span class="fmt fmt-{f}">{e(S["formati"][f][0])}</span>'


def card(p, r):
    pin = '<span class="badge pin">In evidenza</span> ' if p.get("pinned") else ""
    return (f'<a class="card" href="{r}articoli/{p["slug"]}/" data-fmt="{p["fmt"]}">'
            f'<div class="cover" data-cover="{p["cover"]}"></div><div class="body">{fmt_badge(p["fmt"])}'
            f'<span class="eyebrow">{e(AREE[p["area"]][1])}</span><h3>{p["title"]}</h3><p>{e(p["excerpt"])}</p>'
            f'<div class="meta">{pin}{data_it(p["date"])} · {p["min"]} min</div></div></a>')


def pagina(path, titolo, descr, corpo, nav="", og_type="website", extra_head=""):
    depth = path.count("/")
    r = "../" * depth
    url = (S["base_url"].rstrip("/") + "/" + path.replace("index.html", "")) if S["base_url"] else ""
    full = titolo if titolo == S["titolo"] else f"{titolo} · {S['titolo']}"
    meta_url = f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">' if url else ""
    og_img = f'{S["base_url"].rstrip("/")}/assets/og.png' if S["base_url"] else f"{r}assets/og.png"
    on = lambda k: ' class="on"' if k == nav else ""
    doc = f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(full)}</title>
<meta name="description" content="{e(descr)}">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="{e(S['titolo'])}">
<meta property="og:title" content="{e(titolo)}"><meta property="og:description" content="{e(descr)}">
<meta property="og:image" content="{og_img}"><meta property="og:locale" content="it_IT">
<meta name="twitter:card" content="summary_large_image">
{meta_url}
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/literata.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/style.css?v={VER}">
{extra_head}
</head>
<body>
<header class="site">
  <div class="wrap">
    <a class="brand" href="{r}" aria-label="Home">
      <svg class="cross" viewBox="0 0 34 34" aria-hidden="true"><rect x="12" y="2" width="10" height="30" rx="2.5" fill="var(--accent)"/><rect x="2" y="12" width="30" height="10" rx="2.5" fill="var(--accent)"/><circle cx="17" cy="17" r="3.2" fill="var(--accent-ink)"/></svg>
      <span><span class="brand-name">{e(S['titolo'])}</span><br><span class="brand-handle">{e(S['handle'])}</span></span>
    </a>
    <nav class="menu" aria-label="Menu principale">
      <a href="{r}"{on('home')}>Home</a>
      <a href="{r}articoli/"{on('articoli')}>Articoli</a>
      <a href="{r}argomenti/"{on('argomenti')}>Argomenti</a>
      <a href="{r}chi-sono/"{on('chi-sono')}>Chi sono</a>
    </nav>
  </div>
</header>
<main>
{corpo.replace('{r}', r)}
</main>
<footer class="site">
  <div class="wrap">
    <div>
      <h5>{e(S['titolo'])}</h5>
      <p>I contenuti di questo blog hanno scopo informativo e non sostituiscono il parere del medico. Non vengono proposti diete personalizzate, dosaggi o prodotti commerciali.</p>
      <p>Per un piano su misura: medico dietologo, biologo nutrizionista o dietista iscritti all'albo.</p>
    </div>
    <div>
      <h5>Sezioni</h5>
      <p><a href="{r}articoli/">Articoli</a><br><a href="{r}argomenti/">Argomenti</a><br><a href="{r}chi-sono/">Chi sono</a>{f'<br><a href="{r}domande/">Fai una domanda</a>' if S.get("domande_action") else ""}</p>
    </div>
    <div>
      <h5>Contatti</h5>
      <p><a href="{S['instagram']}" rel="noopener">{e(S['handle'])}</a><br>Instagram · Facebook</p>
      <p><a href="mailto:{S['email']}">{S['email']}</a></p>
      <p style="font-size:12px"><a href="{r}privacy/">Privacy e cookie</a> · Questo sito non usa cookie.</p>
    </div>
  </div>
</footer>
<script src="{r}assets/site.js?v={VER}" defer></script>
{statistiche()}</body>
</html>
"""
    dest = OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(doc, encoding="utf8")
    return url


def box_newsletter():
    if not S["newsletter_action"]:
        # shortcut: nessun servizio newsletter collegato; quando c'è, metti l'indirizzo del modulo in sito.json
        return ('<div class="box"><h3>Due articoli nuovi a settimana</h3>'
                '<p>La newsletter arriva presto. Intanto trovi ogni articolo qui e un riassunto su Instagram.</p></div>')
    return (f'<div class="box"><h3>Due articoli nuovi a settimana</h3>'
            f'<p>Lascia la tua email e ricevi i nuovi articoli. Niente pubblicità, niente prodotti.</p>'
            f'<form class="nl" method="post" action="{e(S["newsletter_action"])}">'
            f'<label for="nl-email" style="position:absolute;left:-9999px">Email</label>'
            f'<input id="nl-email" name="EMAIL" type="email" placeholder="La tua email" autocomplete="email" required>'
            f'<button class="btn" type="submit">Iscriviti</button>'
            f'<input type="text" name="email_address_check" value="" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">'
            f'<input type="hidden" name="locale" value="it">'
            f'<label class="consenso"><input type="checkbox" name="OPT_IN" value="1" required> '
            f'<span>Ho almeno 14 anni e acconsento a ricevere la newsletter. Ho letto l\'<a href="{{r}}privacy/">informativa privacy</a>; '
            f'posso cancellarmi quando voglio.</span></label></form>'
            f'<p class="ok" data-nl-msg role="status" hidden></p></div>')


def ritratto(classe, lato):
    if FOTO:
        return f'<img class="{classe}" src="{{r}}assets/autrice.jpg" alt="{e(S["autrice"])}" width="{lato}" height="{lato}" loading="lazy">'
    return f'<span class="avatar {classe}">{e(S["autrice"][0])}</span>'


def box_autrice():
    num = f', n. {e(S["iscrizione"])}' if S.get("iscrizione") else ""
    albo = f'<br>Iscritta all\'{e(S["ordine"])}{num}' if S.get("ordine") else ""
    return (f'<aside class="box chi-scrive" aria-label="Chi scrive">{ritratto("chi-foto", 72)}'
            f'<div><div class="eyebrow">Chi scrive</div><p><b>{e(S.get("nome_completo", S["autrice"]))}</b>, {e(S["qualifica"])}{albo}</p>'
            f'<p>Ogni giorno al banco rispondo a domande su cibo, integratori e farmaci. Qui lo faccio con calma e con le fonti.</p>'
            f'<a href="{{r}}chi-sono/">Chi sono</a></div></aside>')


def statistiche():
    # GoatCounter: statistiche senza cookie; spento finché "goatcounter" in sito.json è vuoto
    if not S.get("goatcounter"):
        return ""
    return f'<script data-goatcounter="https://{e(S["goatcounter"])}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>\n'


def stat_privacy():
    if not S.get("goatcounter"):
        return ""
    return ("<h2>Statistiche delle visite</h2><p>Per sapere quante persone leggono il blog e quali articoli interessano di più "
            "uso GoatCounter, un servizio di statistica che non usa cookie e non salva nulla sul tuo dispositivo. "
            "Conta le visite in forma aggregata: pagina vista, sito di provenienza, tipo di browser e di dispositivo, "
            "larghezza dello schermo, lingua e Paese. Non conserva il tuo indirizzo IP e non può riconoscerti né seguirti "
            "su altri siti (base giuridica: legittimo interesse a capire quali contenuti sono utili). "
            "Il servizio è gestito da Martin Tournoij (Irlanda) su server nell'Unione europea (Finlandia e Germania) e non cede dati a terzi. "
            "Informativa di GoatCounter: <a href=\"https://www.goatcounter.com/help/privacy\" rel=\"noopener\">GoatCounter Privacy policy</a>.</p>\n")


def avvertenza():
    return ('<div class="avvertenza" role="note"><b>Avvertenza</b>Questo articolo ha scopo informativo e non sostituisce '
            'il parere del medico. Non contiene diagnosi, diete personalizzate o dosaggi. Per un piano su misura rivolgiti '
            'a un medico dietologo, a un biologo nutrizionista o a un dietista iscritti all\'albo. Se prendi farmaci, '
            'chiedi sempre al medico o al farmacista prima di cambiare alimentazione o iniziare un integratore.</div>')


def box_farmaci(p):
    if not p.get("farmaci"):
        return ""
    return (f'<div class="farmaci" role="note"><span class="eyebrow">Se prendi un farmaco</span>'
            f'<p>{p["farmaci"]}</p><p class="chiedi">Nel dubbio, chiedi al tuo farmacista.</p></div>')


def articolo(p, posts):
    toc = re.findall(r'<h2 id="([\w-]+)">(.*?)</h2>', p["body"])
    toc = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc if not i.endswith("fonti"))
    altri = [x for x in posts if x is not p][:4]
    leggi = "".join(f'<a href="{{r}}articoli/{x["slug"]}/">{x["title"]}</a>' for x in altri)
    upd = f' · Aggiornato il {data_it(p["updated"])}' if p["updated"] != p["date"] else ""
    timbro = f'<div class="timbro t-{p["verdetto"]}">{VERDETTI[p["verdetto"]]}</div>' if p.get("verdetto") else ""
    # il riquadro farmaci va subito dopo "In breve", così chi prende farmaci lo vede prima di leggere il resto
    body = re.sub(r'(<div class="inbreve">.*?</div>)', lambda m: m.group(1) + box_farmaci(p), p["body"], count=1, flags=re.S)
    if p.get("farmaci") and body == p["body"]:
        body = box_farmaci(p) + body
    corpo = f"""<section class="wrap">
  <div class="post">
    <article>
      <div class="crumbs"><a href="{{r}}">Home</a> › <a href="{{r}}argomenti/#area-{p['area']}">{e(AREE[p['area']][1])}</a></div>
      <header>
        <div class="tags">{fmt_badge(p['fmt'])}<span class="eyebrow">{e(AREE[p['area']][1])}</span></div>
        {timbro}<h1>{p['title']}</h1>
        <p class="sub">{p['sub']}</p>
        <div class="byline">{ritratto("", 36)}<span><b>{e(S['autrice'])}</b>, {e(S['qualifica'])}<br>Pubblicato il {data_it(p['date'])}{upd} · {p['min']} min<br>Fonti controllate il {data_it(p['controllato'])}</span></div>
      </header>
      <div class="post-cover" data-cover="{p['cover']}"></div>
      <div class="prose">
{body}
{avvertenza()}
{box_autrice()}
        <div class="share"><span>Condividi:</span><button class="chip" type="button" data-share>Copia link</button><span class="ok" data-share-ok hidden></span></div>
      </div>
    </article>
    <aside class="side">
      <div class="box"><h4>In questo articolo</h4><ul class="toc">{toc}</ul></div>
      <div class="box"><h4>Leggi anche</h4><div class="mini">{leggi}</div></div>
    </aside>
  </div>
</section>"""
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": re.sub("<[^>]+>", "", p["title"]),
          "datePublished": p["date"], "dateModified": p["updated"], "inLanguage": "it",
          "author": {"@type": "Person", "name": S.get("nome_completo", S["autrice"]), "jobTitle": "Farmacista", "url": S["base_url"] + "chi-sono/"}}
    head = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    return pagina(f"articoli/{p['slug']}/index.html", re.sub("<[^>]+>", "", p["title"]), p["excerpt"], corpo,
                  nav="articoli", og_type="article", extra_head=head)


def home(posts):
    normali = [p for p in posts if not p.get("pinned")]
    top = normali[0] if normali else posts[0]
    manifesto = next((p for p in posts if p.get("pinned")), None)
    recenti = "".join(card(p, "{r}") for p in [x for x in normali if x is not top][:3])
    link_manifesto = f'<a class="btn" href="{{r}}articoli/{manifesto["slug"]}/">Leggi il manifesto del blog</a>' if manifesto else ""
    corpo = f"""<section class="wrap" id="v-home">
  <div class="hero">
    <div>
      <div class="eyebrow">Nutrizione spiegata dal banco della farmacia</div>
      <h1>Cibo, farmaci e falsi miti, spiegati con calma.</h1>
      <p>Il martedì e il sabato un articolo su quello che le persone mi chiedono davvero in farmacia. Fonti verificate, parole semplici, e quando serve un consiglio chiaro: parlane con lo specialista.</p>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn" href="{{r}}articoli/{top['slug']}/">Leggi l'ultimo articolo</a>
        <a class="btn ghost" href="{{r}}argomenti/">Esplora gli argomenti</a>
      </div>
    </div>
    <div class="hero-art">
      <a class="feature" href="{{r}}articoli/{top['slug']}/">
        <div class="cover" data-cover="{top['cover']}"></div>
        <div class="body">
          {fmt_badge(top['fmt'])} <span class="eyebrow">{e(AREE[top['area']][1])} · Ultimo articolo</span>
          <h2>{top['title']}</h2>
          <div class="meta">{data_it(top['date'])} · {top['min']} min di lettura</div>
        </div>
      </a>
    </div>
  </div>

  <div class="pharm">
    <div class="pharm-head">
      <span class="eyebrow">Inizia da qui</span>
      <h2>Il farmacista: il professionista della salute che hai sotto casa</h2>
      <p>Pensalo come un navigatore: non guida al posto tuo, ma ti evita le strade sbagliate e ti dice quando chiedere a un esperto. Senza appuntamento e senza pagare.</p>
    </div>
    <div class="fronts">
      <div class="front"><svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="15" cy="20" r="10" fill="none" stroke="var(--accent)" stroke-width="3"/><rect x="22" y="12" width="12" height="16" rx="6" fill="var(--accent-2)"/></svg><b>Cibo e farmaci</b><span>Le interazioni da conoscere: pompelmo, latte, caffè.</span></div>
      <div class="front"><svg viewBox="0 0 40 40" aria-hidden="true"><rect x="12" y="6" width="16" height="28" rx="5" fill="none" stroke="var(--accent)" stroke-width="3"/><line x1="12" y1="18" x2="28" y2="18" stroke="var(--accent-2)" stroke-width="3"/></svg><b>Integratori</b><span>Servono? Hanno prove? Sono sicuri con quello che prendi?</span></div>
      <div class="front"><svg viewBox="0 0 40 40" aria-hidden="true"><rect x="8" y="6" width="24" height="28" rx="3" fill="none" stroke="var(--accent)" stroke-width="3"/><line x1="13" y1="14" x2="27" y2="14" stroke="var(--accent-2)" stroke-width="3"/><line x1="13" y1="21" x2="23" y2="21" stroke="var(--accent)" stroke-width="3"/></svg><b>Etichette e prodotti speciali</b><span>Senza glutine, infanzia, alimenti a fini medici speciali.</span></div>
      <div class="front"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M20 4 L32 20 L20 36 L8 20 Z" fill="none" stroke="var(--accent)" stroke-width="3"/><circle cx="20" cy="20" r="4" fill="var(--accent-2)"/></svg><b>Orientamento</b><span>Quando serve una visita, ti dico da chi andare.</span></div>
    </div>
    <div class="pharm-foot">
      <p><b>Cosa non faccio:</b> diagnosi, diete, piani alimentari personalizzati. Per quelli: medico, dietologo, biologo nutrizionista o dietista.</p>
      {link_manifesto}
    </div>
  </div>

  <div class="sec-title"><h2>Articoli recenti</h2><a href="{{r}}articoli/">Vedi tutti</a></div>
  <div class="grid">{recenti}</div>

  <div class="two">
    {box_newsletter()}
    <div class="box">
      <h3>Seguimi su Instagram e Facebook</h3>
      <p>Per ogni articolo pubblico un carosello e qualche storia con quiz e "mito o realtà?". L'articolo completo è sempre qui, link in bio.</p>
      <a class="badge" href="{S['instagram']}" rel="noopener">{e(S['handle'])}</a>
    </div>
  </div>
</section>"""
    return pagina("index.html", S["titolo"], S["descrizione"], corpo, nav="home")


def archivio(posts):
    legenda = "".join(f'<button type="button" data-fmt-filter="{k}" aria-pressed="false">{fmt_badge(k)}<b>{e(v[0])}</b>{e(v[1])}</button>'
                      for k, v in S["formati"].items())
    corpo = f"""<section class="wrap">
  <div class="sec-title" style="margin-top:0"><h1 style="font:800 28px/1.1 var(--f-display);margin:0">Tutti gli articoli</h1><span class="meta">Filtra per formato</span></div>
  <div class="legend">{legenda}</div>
  <div class="grid">{''.join(card(p, '{r}') for p in posts)}</div>
</section>"""
    return pagina("articoli/index.html", "Tutti gli articoli", "Tutti gli articoli del blog, dal più recente.", corpo, nav="articoli")


def argomenti(posts):
    righe = []
    for n, nome, sotto in S["aree"]:
        mie = [p for p in posts if p["area"] == n]
        links = "".join(f'<br><a href="{{r}}articoli/{p["slug"]}/">{p["title"]}</a>' for p in mie)
        righe.append(f'<div class="area" id="area-{n}"><span class="n">{n:02d}</span><div><b>{e(nome)}</b><span>{e(sotto)}{links}</span></div></div>')
    corpo = f"""<section class="wrap">
  <div class="sec-title" style="margin-top:0"><h1 style="font:800 28px/1.1 var(--f-display);margin:0">Argomenti</h1><span class="meta">16 aree, a rotazione nel calendario</span></div>
  <p style="max-width:62ch;color:var(--muted);margin:0 0 18px">Gli articoli seguono 16 aree tematiche. Il calendario editoriale le alterna, così in un mese si toccano tutti i temi una volta.</p>
  <div class="areas">{''.join(righe)}</div>
</section>"""
    return pagina("argomenti/index.html", "Argomenti", "Le 16 aree tematiche del blog.", corpo, nav="argomenti")


def chi_sono(posts):
    manifesto = next((p for p in posts if p.get("pinned")), None)
    btn = f'<a class="btn ghost" href="{{r}}articoli/{manifesto["slug"]}/">Perché ho aperto questo blog</a> ' if manifesto else ""
    if S.get("domande_action"):
        btn += '<a class="btn" href="{r}domande/">Fai una domanda</a>'
    btn = f'<p style="margin:0 0 18px;display:flex;gap:8px;flex-wrap:wrap">{btn}</p>' if btn else ""
    corpo = f"""<section class="wrap">
  <div class="about">
    <div class="portrait">
      {ritratto("ritratto", 480) if FOTO else '<svg viewBox="0 0 120 120" width="60%" aria-hidden="true"><circle cx="60" cy="44" r="22" fill="var(--accent)" opacity=".85"/><path d="M20 112c4-26 20-40 40-40s36 14 40 40" fill="var(--accent)" opacity=".55"/></svg>'}
    </div>
    <div>
      <div class="eyebrow">Chi sono</div>
      <h1 style="font:800 clamp(28px,4.5vw,40px)/1.1 var(--f-display);margin:6px 0 14px">{e(S['autrice'])}, farmacista</h1>
      <div class="prose">
        <p>Ogni giorno al banco ricevo domande su cibo, integratori e farmaci. Questo blog nasce per rispondere con calma, con fonti verificate e senza promesse miracolose.</p>
        <p>Non preparo diete e non sostituisco il medico. Il mio ruolo è spiegare, smontare i falsi miti e aiutarti a capire a chi rivolgerti: medico, dietologo, biologo nutrizionista o dietista.</p>
      </div>
      {btn}
    </div>
  </div>
</section>"""
    return pagina("chi-sono/index.html", "Chi sono", f"{S['autrice']}, {S['qualifica']}: chi scrive questo blog.", corpo, nav="chi-sono")


def domande():
    # Modulo Forminit: arriva una mail a Marianna con reply-to = chi scrive; spento finché "domande_action" è vuoto
    corpo = f"""<section class="wrap"><div class="prose page-legal">
<div class="eyebrow">La domanda dal banco</div>
<h1>Fai una domanda</h1>
<p>Hai un dubbio su cibo, integratori, etichette o su come un alimento va d'accordo con i farmaci? Scrivimi: ti rispondo per email, di solito entro qualche giorno.</p>
<ul>
<li><b>Niente dati personali sulla salute:</b> non scrivere diagnosi, esami o i farmaci che prendi. Fai la domanda in modo generale.</li>
<li>La mia risposta è un'<b>informazione generale</b>, non una consulenza, una diagnosi o una dieta. Per il tuo caso ci sono il medico e il farmacista di fiducia.</li>
<li>Se me lo permetti, la domanda può diventare un articolo, <b>riscritta e senza nulla che ti renda riconoscibile</b>.</li>
</ul>
<form class="domanda box" method="post" enctype="multipart/form-data" action="{e(S['domande_action'])}">
<label for="d-nome">Nome</label>
<input id="d-nome" name="fi-sender-firstName" type="text" autocomplete="given-name" required>
<label for="d-email">Email (per risponderti)</label>
<input id="d-email" name="fi-sender-email" type="email" autocomplete="email" required>
<label for="d-testo">La tua domanda</label>
<textarea id="d-testo" name="fi-text-domanda" rows="6" maxlength="2000" required></textarea>
<input type="text" name="_gotcha" value="" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
<label class="consenso"><input type="checkbox" required> <span>Ho almeno 14 anni e ho letto l'<a href="{{r}}privacy/#domande">informativa privacy</a>.</span></label>
<label class="consenso"><input type="checkbox" name="fi-checkbox-pubblicazione" value="yes"> <span>Facoltativo: acconsento che la mia domanda sia pubblicata sul blog, riscritta e in forma anonima.</span></label>
<button class="btn" type="submit">Invia la domanda</button>
</form>
</div></section>"""
    grazie = """<section class="wrap"><div class="prose page-legal">
<h1>Grazie, domanda ricevuta</h1>
<p>Ti rispondo all'email che hai indicato, di solito entro qualche giorno. Controlla anche la cartella spam.</p>
<p><a class="btn" href="{r}articoli/">Intanto, leggi gli articoli</a></p>
</div></section>"""
    pagina("domande/grazie/index.html", "Domanda ricevuta", "Grazie per la tua domanda.", grazie)
    return pagina("domande/index.html", "Fai una domanda", "Fai una domanda alla farmacista su cibo, integratori e farmaci: rispondo per email.", corpo)


def domande_privacy():
    if not S.get("domande_action"):
        return ""
    return ("<h2 id=\"domande\">Domande dal sito</h2><p>Se usi il modulo «Fai una domanda», uso il tuo nome, la tua email e il testo "
            "solo per risponderti (base giuridica: la tua richiesta). Non inserire dati sulla tua salute. "
            "Pubblico una domanda sul blog solo se hai spuntato la casella apposita (base giuridica: il tuo consenso, revocabile "
            "quando vuoi), riscritta e senza nome né dettagli che ti rendano riconoscibile. Conservo le domande per il tempo "
            "necessario a rispondere e comunque non oltre 12 mesi.</p>"
            "<p>Il modulo è gestito da Forminit (UXPLUS LTD, Regno Unito), che tratta i dati per conto della titolare come "
            "responsabile del trattamento, su server Amazon Web Services nell'Unione europea (Irlanda). Il Regno Unito è "
            "riconosciuto dalla Commissione europea come Paese con protezione adeguata dei dati. La notifica della domanda "
            "arriva nella casella Gmail del blog. Informativa di Forminit: "
            "<a href=\"https://forminit.com/privacy-policy\" rel=\"noopener\">Forminit Privacy Policy</a>.</p>\n")


def privacy():
    nl = ("<h2>Newsletter</h2><p>Se ti iscrivi, il tuo indirizzo email viene usato solo per inviarti i nuovi articoli. "
          "La base giuridica è il tuo consenso, che dai spuntando la casella del modulo e confermando l'iscrizione "
          "dall'email che ricevi. Puoi revocarlo quando vuoi con il link presente in ogni email: il tuo indirizzo "
          "viene allora tolto dalla lista. L'iscrizione è riservata a chi ha almeno 14 anni.</p>"
          "<p>L'invio è affidato a Brevo (Sendinblue SAS, Francia), che tratta i dati per conto della titolare "
          "come responsabile del trattamento, su server nell'Unione europea. Le email non contengono strumenti "
          "per sapere se e quando le apri.</p>") if S["newsletter_action"] else ""
    corpo = f"""<section class="wrap"><div class="prose page-legal">
<h1>Privacy e cookie</h1>
<p><b>Titolare del trattamento:</b> Marianna Armonici, contattabile a <a href="mailto:{S['email']}">{S['email']}</a>.</p>
<h2>Cookie</h2>
<p>Questo sito non usa cookie, né tecnici né di profilazione, e non usa strumenti di pubblicità{" né di statistica" if not S.get("goatcounter") else ""}. Per questo non trovi un banner dei cookie.</p>
<p>I caratteri tipografici sono salvati sul sito stesso: la pagina non chiama servizi esterni come Google Fonts.</p>
<h2>Dati di navigazione</h2>
<p>Il sito è ospitato da GitHub Pages (GitHub, Inc., Stati Uniti). Come ogni server web, registra per motivi di sicurezza dati tecnici come l'indirizzo IP di chi visita (base giuridica: legittimo interesse alla sicurezza del sito). La titolare non riceve né usa questi dati. GitHub aderisce all'EU-U.S. Data Privacy Framework. Informativa di GitHub: <a href="https://docs.github.com/it/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub Privacy Statement</a>.</p>
{stat_privacy()}{domande_privacy()}<h2>Email</h2>
<p>Se scrivi all'indirizzo del blog, uso il tuo nome, la tua email e quello che scrivi solo per risponderti (base giuridica: la tua richiesta). Conservo i messaggi per il tempo necessario a rispondere e comunque non oltre 12 mesi. La casella di posta è gestita con Gmail (Google). Non scrivermi dati sulla tua salute: per quelli rivolgiti al tuo medico o in farmacia.</p>
{nl}
<h2>Cosa non faccio</h2>
<p>Non vendo né cedo dati, non faccio profilazione e non uso i tuoi dati per pubblicità.</p>
<h2>I tuoi diritti</h2>
<p>Puoi chiedere in ogni momento di accedere ai tuoi dati, correggerli o cancellarli, limitarne l'uso, opporti o riceverli in un formato leggibile (articoli 15-22 del Regolamento UE 2016/679), scrivendo all'indirizzo sopra: rispondo entro un mese. Puoi anche presentare reclamo al Garante per la protezione dei dati personali (<a href="https://www.garanteprivacy.it" rel="noopener">garanteprivacy.it</a>).</p>
<p class="meta">Ultimo aggiornamento: {"13" if S.get("domande_action") else "12"} dicembre 2026</p>
</div></section>"""
    return pagina("privacy/index.html", "Privacy e cookie", "Informativa privacy e cookie del blog.", corpo)


def main():
    posts = leggi_articoli()
    if OUT.exists():
        shutil.rmtree(OUT)  # docs/ è tutto generato da qui: si rifà da zero ogni volta
    shutil.copytree(ROOT / "assets", OUT / "assets")
    urls = [home(posts), archivio(posts), argomenti(posts), chi_sono(posts), privacy()]
    urls += [articolo(p, posts) for p in posts]
    if S.get("domande_action"):
        urls.append(domande())
    pagina("404.html", "Pagina non trovata", "Pagina non trovata.",
           f'<section class="wrap"><h1>Pagina non trovata</h1><p><a class="btn" href="{S['base_url'] or '/'}">Torna alla home</a></p></section>')
    (OUT / ".nojekyll").write_text("")
    host = re.sub(r"^https?://|/.*$", "", S["base_url"])
    if host and not host.endswith("github.io"):
        (OUT / "CNAME").write_text(host + "\n")  # senza questo file GitHub Pages perde il dominio a ogni build
    if S["base_url"]:
        (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                         + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>\n", encoding="utf8")
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {S['base_url'].rstrip('/')}/sitemap.xml\n")
    print(f"Fatto: {len(posts)} articoli, {len(urls) + 1} pagine in {OUT}")


if __name__ == "__main__":
    main()
