import re
from core import *
from content import *

HX_I = {
'bus':'<path d="M8 6v6"/><path d="M15 6v6"/><path d="M2 12h19.6"/><path d="M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/>',
'building':'<path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z"/><path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2"/><path d="M10 6h4"/><path d="M10 10h4"/><path d="M10 14h4"/><path d="M10 18h4"/>',
'type':'<polyline points="4 7 4 4 20 4 20 7"/><line x1="9" x2="15" y1="20" y2="20"/><line x1="12" x2="12" y1="4" y2="20"/>',
'construction':'<rect x="2" y="6" width="20" height="8" rx="1"/><path d="M17 14v7"/><path d="M7 14v7"/><path d="M17 3v3"/><path d="M7 3v3"/><path d="M10 14 2.3 6.3"/><path d="m14 6 7.7 7.7"/><path d="m8 6 8 8"/>',
'stand':'<path d="M2 3h20"/><path d="M21 3v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V3"/><path d="m7 21 5-5 5 5"/>',
'window':'<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/>',
'signpost':'<path d="M12 13v8"/><path d="M12 3v3"/><path d="M18 6a2 2 0 0 1 1.387.56l2.307 2.22a1 1 0 0 1 0 1.44l-2.307 2.22A2 2 0 0 1 18 13H6a2 2 0 0 1-1.387-.56l-2.306-2.22a1 1 0 0 1 0-1.44l2.306-2.22A2 2 0 0 1 6 6z"/>',
'layers':'<path d="M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
'store':'<path d="m2 7 4.41-4.41A2 2 0 0 1 7.83 2h8.34a2 2 0 0 1 1.42.59L22 7"/><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M15 22v-4a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v4"/><path d="M2 7h20"/>',
}
HX = [
 ('bus','bus',('Vehicle signs','Σήμανση οχημάτων'),('Bus wrap, Limassol','Επένδυση λεωφορείου, Λεμεσός'),'50% 62%'),
 ('hero-facade','building',('Building wraps','Επενδύσεις κτιρίων'),('Full facade graphics, Limassol','Γραφικά πρόσοψης, Λεμεσός'),'42% 50%'),
 ('letters-3d','type',('3D letters','3D γράμματα'),('Built-up letters, medical centre','Ανάγλυφα γράμματα, ιατρικό κέντρο'),'50% 45%'),
 ('hoarding-big','construction',('Hoardings','Περιφράξεις'),('Site hoarding, seafront development','Περίφραξη εργοταξίου, παραλιακό έργο'),'50% 55%'),
 ('expo-telecom','stand',('Exhibition stands','Περίπτερα εκθέσεων'),('Telecom stand, trade fair','Περίπτερο τηλεπικοινωνιών, έκθεση'),'50% 40%'),
 ('frosted','window',('Window graphics','Γραφικά τζαμιών'),('Frosted glass manifestation, office','Αμμοβολή σε τζάμια γραφείου'),'50% 50%'),
 ('office-sign','signpost',('Office signs','Πινακίδες γραφείων'),('Acrylic reception signs','Ακρυλικές πινακίδες υποδοχής'),'50% 40%'),
 ('acrylic-shelves','layers',('Acrylic displays','Ακρυλικές προθήκες'),('Acrylic book display, retail','Ακρυλική προθήκη βιβλίων, κατάστημα'),'50% 45%'),
 ('cutout','store',('Shop displays','Σημεία πώλησης'),('Life-size cutout, store entrance','Ομοίωμα φυσικού μεγέθους, είσοδος καταστήματος'),'50% 30%'),
]

def fmt_date(p, d):
    y, m, dd = d.split('-')
    en = ['January','February','March','April','May','June','July','August','September','October','November','December']
    el = ['Ιανουαρίου','Φεβρουαρίου','Μαρτίου','Απριλίου','Μαΐου','Ιουνίου','Ιουλίου','Αυγούστου','Σεπτεμβρίου','Οκτωβρίου','Νοεμβρίου','Δεκεμβρίου']
    return f'{int(dd)} {en[int(m)-1]} {y}' if p.lang == 'en' else f'{int(dd)} {el[int(m)-1]} {y}'

def quote_form(p, compact=False, pre=None):
    x = p.x
    picks = ''.join(f'<label class="pick"><input type="checkbox" name="svc" value="{E(p.x(*s["name"]))}" data-k="{s["slug"]}"{" checked" if s["slug"]==pre else ""}><span>{p.x(*s["name"])}</span></label>' for s in SERVICES)
    picks += f'<label class="pick"><input type="checkbox" name="svc" value="other" data-k="other"><span>{x("Something else","Κάτι άλλο")}</span></label>'
    return f'''<div class="form rv d1">
   <form id="qf" novalidate data-next="{p.u('thank-you.html')}" data-sending="{x('Sending…','Αποστολή…')}" data-lang="{p.lang}" data-err="{x('Sorry, that did not send. Please try again, or call us on 25 865 000.','Λυπούμαστε, η αποστολή απέτυχε. Δοκιμάστε ξανά ή καλέστε μας στο 25 865 000.')}">
    <div class="steps" id="steps"><span class="on">01 · {x('Service','Υπηρεσία')}</span><span>02 · {x('Details','Στοιχεία')}</span></div>
    <div id="p1">
     <fieldset><legend>{x('What do you need?','Τι χρειάζεστε;')}</legend><div class="picks" id="picks">{picks}</div></fieldset>
     <div class="foot"><small>{x('Choose one or more. Takes under a minute.','Επιλέξτε ένα ή περισσότερα. Χρειάζεται λιγότερο από ένα λεπτό.')}</small><button class="btn btn-r" type="button" id="go"><span class="bt">{x('Continue','Συνέχεια')}</span><span class="bi" style="margin:0 0 0 3px">{ICON('arrow')}</span></button></div>
    </div>
    <div id="p2" hidden>
     <div class="row2">
      <div class="field" id="f-name"><label for="name">{x('Name','Όνομα')}</label><input id="name" name="name" autocomplete="name"><span class="err">{x('Please add your name.','Συμπληρώστε το όνομά σας.')}</span></div>
      <div class="field" id="f-phone"><label for="phone">{x('Phone','Τηλέφωνο')}</label><input id="phone" name="phone" type="tel" inputmode="tel" autocomplete="tel"><span class="err">{x('Add a phone number or an email.','Προσθέστε τηλέφωνο ή email.')}</span></div>
     </div>
     <div class="row2">
      <div class="field" id="f-email"><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email"><span class="err">{x('That email looks incomplete, for example name@company.com.','Το email φαίνεται ελλιπές, για παράδειγμα name@company.com.')}</span></div>
      <div class="field"><label for="company">{x('Company','Εταιρεία')} <em>({x('optional','προαιρετικό')})</em></label><input id="company" name="company" autocomplete="organization"></div>
     </div>
     <div class="row2">
      <div class="field"><label for="size">{x('Size and quantity','Μέγεθος και ποσότητα')} <em>({x('optional','προαιρετικό')})</em></label><input id="size" name="size" placeholder="{x('e.g. 3 × 1 m, 2 pieces','π.χ. 3 × 1 m, 2 τεμάχια')}"></div>
      <div class="field"><label for="date">{x('Needed by','Ημερομηνία')} <em>({x('optional','προαιρετικό')})</em></label><input id="date" name="date" type="date"></div>
     </div>
     <div class="field"><label for="msg">{x('Details','Λεπτομέρειες')} <em>({x('optional','προαιρετικό')})</em></label><textarea id="msg" name="msg" placeholder="{x('Indoor or outdoor, where it goes, installation needed','Εσωτερικό ή εξωτερικό, πού θα τοποθετηθεί, αν χρειάζεται τοποθέτηση')}"></textarea></div>
     <p class="art-note">{x('Have artwork or a sketch? Email it to','Έχετε σχέδιο ή αρχείο; Στείλτε το στο')} <a href="mailto:{MAIL}">{MAIL}</a>{x(' after you send this.',' αφού στείλετε τη φόρμα.')}</p>
     <div class="foot"><button class="plain" type="button" id="back">{ICON('arrow-l')}{x('Back','Πίσω')}</button><button class="btn btn-r" type="submit" id="send"><span class="bt">{x('Get a quote','Ζητήστε προσφορά')}</span><span class="bi" style="margin:0 0 0 3px">{ICON('arrow')}</span></button></div>
     <p class="fe" id="fe" role="alert" hidden></p>
     {NOTE(p, 'fm')}
    </div>
   </form>
  </div>'''

def contact_rows(p):
    x = p.x
    return f'''<div class="ct-rows rv d2">
    <a href="{TELH}"><b>{x('Phone','Τηλέφωνο')}</b><span>{TEL}</span>{ICON('ur')}</a>
    <a href="{WAH(p)}" target="_blank" rel="noopener"><b>WhatsApp</b><span>{x('Message us','Στείλτε μας μήνυμα')}</span>{ICON('ur')}</a>
    <a href="mailto:{MAIL}"><b>Email</b><span>{MAIL}</span>{ICON('ur')}</a>
    <a href="{MAPS}" target="_blank" rel="noopener"><b>{x('Visit','Διεύθυνση')}</b><span>{x('Alpeon 4, Agios Sylas, 4193 Limassol','Αλπέων 4, Άγιος Σύλλας, 4193 Λεμεσός')}</span>{ICON('ur')}</a>
    <div><b>{x('Hours','Ωράριο')}</b><span>{x('Monday to Friday, until 17:00','Δευτέρα με Παρασκευή, έως τις 17:00')}</span></div>
   </div>'''

def proj_card(p, pr, sizes='(max-width:640px) 100vw, 50vw', three=False):
    s = SV[pr['svc']]
    return f'''<article class="pj{'' if three else ' rv'}" data-s="{pr['svc']}">
  <div class="im">{p.img(pr['imgs'][0], p.x(*pr['title']), sizes)}<span class="go" aria-hidden="true">{ICON('ur')}</span></div>
  <div class="pj-m"><h3><a class="stretch" href="{p.u('work/'+pr['slug']+'.html')}">{p.x(*pr['title'])}</a></h3><span class="mono">{p.x(*pr['client'])}</span></div>
  {'' if three else f'<p>{p.x(*pr["summary"])}</p>'}
 </article>'''

def quote_section(p, pre=None, svc_name=None):
    """Inline quote form with the service ticked, so visitors can enquire without leaving the page."""
    x = p.x
    QH = {'acrylic': ('acrylic signs and displays', 'ακρυλικές πινακίδες και stands'), 'installations': ('your installation', 'την τοποθέτησή σας'),
          'exhibition-display': ('your stand or display', 'το περίπτερο ή το σύστημα προβολής σας'), 'large-format-printing': ('your large format print', 'την εκτύπωση μεγάλου μεγέθους')}
    h = x(f'Get a quote for {QH[pre][0]}.', f'Ζητήστε προσφορά για {QH[pre][1]}.') if svc_name else x('Get a quote.','Ζητήστε προσφορά.')
    return f'''<section class="sec qs" id="quote">
 <div class="wrap quote">
  <div>
   <p class="label rv" style="margin-bottom:24px">{x('Get a quote','Ζητήστε προσφορά')}</p>
   <h2 class="rv d1">{h}</h2>
   <p class="lead rv d2">{x('Two short steps. Attach artwork if you have it, and we come back with a price and a proof.','Δύο σύντομα βήματα. Επισυνάψτε αρχεία αν έχετε, και επανερχόμαστε με τιμή και δοκίμιο.')}</p>
   {contact_rows(p)}
  </div>
  {quote_form(p, pre=pre)}
 </div>
</section>'''

def clients_row(p, cls=''):
    x = p.x
    return f'''<section class="{cls}"><div class="wrap"><div class="trust">
   <p class="trust-h">{x('Trusted by brands across Cyprus','Μας εμπιστεύονται εταιρείες σε όλη την Κύπρο')}</p>
   <ul data-st>{''.join(f'<li>{t}</li>' for t in CLIENTS)}</ul>
  </div></div></section>'''

# ---------------- Home ----------------
def home(p):
    x = p.x
    cards = ''.join(f'''<article class="card{' dk' if i%2 else ''}"><div class="card-in">
 <div class="card-ph">{p.img(k, x(*n), '(max-width:640px) 80vw, 380px')}</div>
 <div class="card-tx"><h3>{x(*n)}</h3>
 <p>{x(*d)}</p><ul>{''.join(f'<li>{x(*t)}</li>' for t in tags)}</ul>
 <a class="card-go" href="{p.u('services/'+sv+'.html')}">{x('Explore','Δείτε περισσότερα')}<i>{ICON('ur')}</i></a></div></div></article>''' for i,(k,n,d,tags,sv) in enumerate(HOME_CARDS))
    AR = '<svg class="ic ar"><use href="#i-ur"/></svg>'
    table = ''.join(f'<a class="row" href="{p.u("services/"+sv+".html")}"><b class="nm" style="font-weight:inherit">{x(*n)}</b><span>{x(*c)}</span>{AR}</a>' for n,c,sv in PRODUCTS)
    table += f'<a class="row ask" href="{p.u("contact.html")}"><b class="nm" style="font-weight:inherit">{x("Something else?","Κάτι άλλο;")}</b><span>{x("Ask us","Ρωτήστε μας")}</span>{AR}</a>'
    sl = [PJ[s] for s in SLIDES]
    slides = ''.join(f'<div class="ws-s{" on" if i==0 else ""}" data-t="{E(x(*s["title"]))}" data-c="{E(x(*s["client"]))}" data-h="{p.u("work/"+s["slug"]+".html")}">{p.img(s["imgs"][0], x(*s["title"]), "(max-width:1480px) 100vw, 1400px", eager=False).replace("<img ","<img draggable=\"false\" ")}</div>' for i,s in enumerate(sl))
    thumbs = ''.join(f'<button type="button" class="{"on" if i==0 else ""}" aria-label="{x("Show","Προβολή")} {E(x(*s["title"]))}">{p.img(s["imgs"][0], "", "92px")}<i></i></button>' for i,s in enumerate(sl))
    P = ICON('plus')
    faqs = ''.join(f'<details class="rv"><summary>{x(*q)}{P}</summary><div class="ans"><p>{x(*a)}</p></div></details>' for q,a in HOME_FAQ)
    tabs = ''.join(f'<button type="button" role="tab" class="hx-t{" on" if i==0 else ""}" aria-selected="{"true" if i==0 else "false"}" data-i="{i}" data-cap="{E(x(*cap))}"><svg viewBox="0 0 24 24" aria-hidden="true">{HX_I[ic]}</svg><span>{x(*lab)}</span><i></i></button>' for i,(k,ic,lab,cap,pos) in enumerate(HX))
    slides = ''.join(f'<figure class="hx-s{" on" if i==0 else ""}" aria-hidden="{"false" if i==0 else "true"}">{p.img(k, x(*cap), "(max-width:1080px) 100vw, 58vw", eager=(i==0), style="object-position:"+pos)}</figure>' for i,(k,ic,lab,cap,pos) in enumerate(HX))
    body = f'''<section class="hero" data-hx>
 <div class="wrap hero-g">
  <div class="hero-l">
   <p class="h-eyebrow">{x('Signs and digital printing in Limassol, since 1987','Πινακίδες και ψηφιακή εκτύπωση στη Λεμεσό, από το 1987')}</p>
   <h1>{x('<span class="ln"><span>See the</span></span><span class="ln"><span><em>bigger</em> picture.</span></span>','<span class="ln"><span>Δείτε τη</span></span><span class="ln"><span><em>μεγάλη</em> εικόνα.</span></span>')}</h1>
   <p class="lead">{x('Signage, vehicle wraps, hoardings and displays for the brands and builders of Cyprus. Designed, printed and installed by one team, in our own 2,400 m² facility.','Πινακίδες, επενδύσεις οχημάτων, περιφράξεις και συστήματα προβολής για τις εταιρείες και τους κατασκευαστές της Κύπρου. Σχεδιασμός, εκτύπωση και τοποθέτηση από μία ομάδα, στις δικές μας εγκαταστάσεις των 2.400 m².')}</p>
   <div class="h-acts">
    <a class="h-cta" href="{p.u('contact.html')}">{x('Get a quote','Ζητήστε προσφορά')}</a>
    <a class="h-tel" href="{TELH}">{x('or call','ή καλέστε')} <span>25 865 000</span></a>
   </div>
   {NOTE(p, 'hero-qn')}
   <div class="proof">
    <a class="g-rev" href="{MAPS}" target="_blank" rel="noopener" aria-label="{x('Rated 5.0 out of 5 from 10 Google reviews','Βαθμολογία 5,0 στα 5 από 10 κριτικές Google')}">
     <span class="g">{GOOGLE_G}</span>
     <span><span class="st">{x('5.0','5,0')}<i>{'<svg viewBox="0 0 24 24"><use href="#i-star"/></svg>'*5}</i></span><small>{x('10 Google reviews','10 κριτικές Google')}</small></span>
    </a>
    <ul class="facts"><li><b>1987</b><span>{x('Group founded','Ίδρυση ομίλου')}</span></li><li><b>{x('2,400 m²','2.400 m²')}</b><span>{x('Own facility','Δικές μας εγκαταστάσεις')}</span></li><li><b>17</b><span>{x('Product lines','Κατηγορίες προϊόντων')}</span></li></ul>
   </div>
  </div>
  <div class="hero-media" id="heroMedia" data-px>
   <div class="hm-in"><div class="hm-px"><div class="hx-slides">{slides}</div></div></div>
   <p class="hx-cap" aria-live="polite"><span>{x(*HX[0][3])}</span></p>
  </div>
 </div>
 <div class="wrap hxs-row"><div class="hx-tabs" role="tablist" aria-label="{x('What we make','Τι φτιάχνουμε')}">{tabs}</div></div>
 <div class="wrap">
  <div class="trust">
   <p class="trust-h">{x('Trusted by brands across Cyprus','Μας εμπιστεύονται εταιρείες σε όλη την Κύπρο')}</p>
   <ul data-st>{''.join(f'<li>{t}</li>' for t in CLIENTS)}</ul>
  </div>
 </div>
</section>

<section class="sec" id="studio">
 <div class="wrap">
  <div class="intro">
   <p class="label rv">{x('Since 1987','Από το 1987')}</p>
   <div><p class="say" id="say">{x('We are one of the largest digital printing and signage companies in Cyprus, and a pioneer of large-format print on the island. From a single sticker to a full building wrap, every job is our most important one.','Είμαστε μία από τις μεγαλύτερες εταιρείες ψηφιακών εκτυπώσεων και σήμανσης στην Κύπρο, και πρωτοπόροι στις εκτυπώσεις μεγάλου μεγέθους στο νησί. Από ένα αυτοκόλλητο μέχρι την επένδυση ενός ολόκληρου κτιρίου, κάθε δουλειά είναι η πιο σημαντική μας.')}</p>
   <div class="intro-acts rv">{btn(p.u('about.html'), x('About us','Η εταιρεία'), 'l', 'arrow', after=True)}</div></div>
  </div>
  <div class="intro-g">
   <p class="rv">{x('A 2,400 m² facility in Agios Sylas, where design, printing, CNC cutting and finishing happen under one roof.','Εγκαταστάσεις 2.400 m² στον Άγιο Σύλλα, όπου σχεδιασμός, εκτύπωση, κοπή CNC και φινίρισμα γίνονται κάτω από την ίδια στέγη.')}</p>
   <div class="rvp" style="aspect-ratio:16/9">{p.img('facility', x('Aerial view of the Phil-Andreou facility in Agios Sylas, Limassol','Αεροφωτογραφία των εγκαταστάσεων της Phil-Andreou στον Άγιο Σύλλα, Λεμεσός'), '(max-width:1080px) 100vw, 66vw')}</div>
  </div>
 </div>
</section>

<section class="sec" id="services" style="padding-top:0">
 <div class="hs" id="hs">
  <div class="hs-pin">
   <div class="wrap hs-head">
    <div><p class="label rv" style="margin-bottom:18px">{x('Services','Υπηρεσίες')}</p><h2 class="rv d1">{x('You name it. <span class="mute">We print it.</span>','Πείτε το. <span class="mute">Το τυπώνουμε.</span>')}</h2></div>
    <p class="rv d2">{x('Six areas, seventeen product lines, all made in our own facility. Tell us about your project and we will recommend the right material.','Έξι τομείς, δεκαεπτά κατηγορίες προϊόντων, όλα στις δικές μας εγκαταστάσεις. Πείτε μας για το έργο σας και θα σας προτείνουμε το σωστό υλικό.')}</p>
   </div>
   <div class="hs-view"><div class="hs-track" id="stack" data-st>{cards}</div></div>
   <div class="wrap hs-foot rv"><span class="mono" id="hsn">01 / 06</span><div class="hs-bar"><span id="hsb"></span></div><span class="mono hs-hint">{x('Scroll to explore','Κάντε κύλιση')}</span></div>
  </div>
 </div>
 <div class="wrap">
  <div class="list">
   <div class="list-h"><h3 class="rv">{x('Everything we make','Όλα όσα φτιάχνουμε')}</h3><p class="mono rv d1" style="color:var(--ink-3)">{x('17 product lines','17 κατηγορίες')}</p></div>
   <div class="table" data-st id="table">{table}</div>
  </div>
 </div>
</section>

<section class="dark">
 <div class="wrap sec" style="padding-bottom:clamp(56px,6vw,96px)">
  <p class="label rv" style="margin-bottom:28px">{x('How we work','Πώς δουλεύουμε')}</p>
  <p class="two rv d1">{x('One team from file to fitting. <span>Design, print, CNC cutting and installation under one roof, so nothing gets lost between suppliers.</span>','Μία ομάδα, από το αρχείο μέχρι την τοποθέτηση. <span>Σχεδιασμός, εκτύπωση, κοπή CNC και τοποθέτηση κάτω από την ίδια στέγη, ώστε τίποτα να μη χάνεται ανάμεσα σε προμηθευτές.</span>')}</p>
  <div class="cols">
   <div class="col rv"><p class="mono">01 · {x('Brief and proof','Ενημέρωση και δοκίμιο')}</p><h3>{x('You see it before we print it','Το βλέπετε πριν το τυπώσουμε')}</h3><p>{x('Send a size, a deadline and any artwork. You get a clear price and a proof to approve.','Στείλτε μέγεθος, προθεσμία και αρχεία. Παίρνετε σαφή τιμή και δοκίμιο για έγκριση.')}</p></div>
   <div class="col rv d1"><p class="mono">02 · {x('Production','Παραγωγή')}</p><h3>{x('Made in our own facility','Στις δικές μας εγκαταστάσεις')}</h3><p>{x('Large-surface printers and CNC machines, matched to each material, indoors or out.','Εκτυπωτές μεγάλων επιφανειών και μηχανήματα CNC, για κάθε υλικό, εσωτερικό ή εξωτερικό.')}</p></div>
   <div class="col rv d2"><p class="mono">03 · {x('Installation','Τοποθέτηση')}</p><h3>{x('Fitted by our own team','Από τη δική μας ομάδα')}</h3><p>{x('From shop windows to building facades, anywhere in Cyprus, on the date we agreed.','Από βιτρίνες μέχρι προσόψεις κτιρίων, σε όλη την Κύπρο, την ημερομηνία που συμφωνήσαμε.')}</p></div>
  </div>
  <div class="figs">
   <div class="rv"><b>1987</b><span>{x('Phil-Andreou Group founded','Ίδρυση του Ομίλου Phil-Andreou')}</span></div>
   <div class="rv d1"><b>{x('2,400 m²','2.400 m²')}</b><span>{x('Production facility in Limassol','Εγκαταστάσεις παραγωγής στη Λεμεσό')}</span></div>
   <div class="rv d2"><b>17</b><span>{x('Product lines, made in-house','Κατηγορίες προϊόντων, εσωτερική παραγωγή')}</span></div>
  </div>
 </div>
 <div class="wash" aria-hidden="true"></div>
</section>

<section class="sec" id="work" style="padding-top:clamp(56px,6vw,96px)">
 <div class="wrap">
  <div class="sh">
   <div><p class="label rv" style="margin-bottom:24px">{x('Selected work','Επιλεγμένα έργα')}</p><h2 class="rv d1">{x('Seen all over Cyprus.','Σε όλη την Κύπρο.')}</h2></div>
   <p class="rv d2">{x('Facades, fleets and launch displays for retailers, developers and drinks brands, each printed and fitted by our team.','Προσόψεις, στόλοι και συστήματα προβολής για καταστήματα, κατασκευαστές και εταιρείες ποτών, τυπωμένα και τοποθετημένα από την ομάδα μας.')}</p>
  </div>
  <div class="ws rv d1" id="ws" tabindex="0" aria-roledescription="carousel" aria-label="{x('Selected work','Επιλεγμένα έργα')}">
   <div class="ws-stage" id="wsStage">{slides}</div>
   <div class="ws-bar">
    <div class="ws-meta"><span class="ws-n"><i id="wsN">01</i><em>/ {len(sl):02d}</em></span><div class="ws-t" id="wsT"></div></div>
    <div class="ws-th" id="wsTh">{thumbs}</div>
    <div class="ws-nav"><a class="ws-all" id="wsL" href="{p.u('work/'+sl[0]['slug']+'.html')}" aria-label="{x('Open this project','Άνοιγμα έργου')}">{ICON('ur')}</a><button type="button" id="wsP" aria-label="{x('Previous project','Προηγούμενο έργο')}">{ICON('arrow-l')}</button><button type="button" id="wsX" aria-label="{x('Next project','Επόμενο έργο')}">{ICON('arrow')}</button></div>
   </div>
  </div>
  <div class="rv" style="margin-top:40px">{btn(p.u('work.html'), x('All projects','Όλα τα έργα'), 'l', 'arrow', after=True)}</div>
 </div>
</section>

<section class="sec" id="contact" style="padding-top:0">
 <div class="wrap quote">
  <div>
   <p class="label rv" style="margin-bottom:24px">{x('Get a quote','Ζητήστε προσφορά')}</p>
   <h2 class="rv d1">{x('Tell us what you have in mind.','Πείτε μας τι έχετε στο μυαλό σας.')}</h2>
   <p class="lead rv d2">{x('Two short steps. Attach artwork if you have it, and we come back with a price and a proof. No obligation.','Δύο σύντομα βήματα. Επισυνάψτε αρχεία αν έχετε, και επανερχόμαστε με τιμή και δοκίμιο. Χωρίς δέσμευση.')}</p>
   {contact_rows(p)}
  </div>
  {quote_form(p)}
 </div>
</section>

<section class="sec" id="faq" style="padding-top:0">
 <div class="wrap faq">
  <p class="label rv">{x('FAQ','Συχνές ερωτήσεις')}</p>
  <div>{faqs}</div>
 </div>
</section>'''
    schema = {"@context":"https://schema.org","@type":"LocalBusiness","name":"Phil-Andreou Signs & Digital Printing Solutions","telephone":"+35725865000","email":MAIL,
              "address":{"@type":"PostalAddress","streetAddress":"Alpeon 4, Agios Sylas","postalCode":"4193","addressLocality":"Limassol","addressCountry":"CY"},
              "aggregateRating":{"@type":"AggregateRating","ratingValue":"5.0","reviewCount":"10"},"foundingDate":"1987"}
    return layout(p, x('Phil-Andreou Signs &amp; Digital Printing Solutions, Limassol','Phil-Andreou Signs &amp; Digital Printing Solutions, Λεμεσός'),
                  x('Large-format printing, signage, vehicle wraps, construction hoardings and displays. Designed, printed and installed in Limassol, Cyprus.','Εκτυπώσεις μεγάλου μεγέθους, πινακίδες, επενδύσεις οχημάτων, περιφράξεις εργοταξίων και συστήματα προβολής. Σχεδιασμός, εκτύπωση και τοποθέτηση στη Λεμεσό.'),
                  body, 'home', schema=schema)

# ---------------- About ----------------
def about(p):
    x = p.x
    body = page_hero(p, [(p.u('index.html'), x('Home','Αρχική'))], x('About us','Η εταιρεία'),
        x(['Part of the', 'picture <em>since 1987.</em>'], ['Μέρος της', 'εικόνας <em>από το 1987.</em>']),
        x('Phil-Andreou Signs &amp; Digital Printing Solutions is the print and signage company of the Phil-Andreou Group, based in Limassol and working across Cyprus.','Η Phil-Andreou Signs &amp; Digital Printing Solutions είναι η εταιρεία εκτυπώσεων και σήμανσης του Ομίλου Phil-Andreou, με έδρα τη Λεμεσό και δραστηριότητα σε όλη την Κύπρο.'),
        'stand-kit', x('Phil-Andreou branded display stand, roll-up and counter','Επώνυμο σύστημα προβολής Phil-Andreou με roll-up και πάγκο'))
    body += f'''
<section class="sec">
 <div class="wrap">
  <div class="intro">
   <p class="label rv">{x('Who we are','Ποιοι είμαστε')}</p>
   <p class="say" id="say">{x('We are one of the largest digital printing and signage companies in Cyprus, and a pioneer of large-format print on the island. Designers, printers, CNC operators and installers work side by side, so the people who quote your job are the people who make and fit it.','Είμαστε μία από τις μεγαλύτερες εταιρείες ψηφιακών εκτυπώσεων και σήμανσης στην Κύπρο, και πρωτοπόροι στις εκτυπώσεις μεγάλου μεγέθους στο νησί. Γραφίστες, χειριστές εκτυπωτών και CNC και τεχνικοί τοποθέτησης δουλεύουν δίπλα δίπλα, ώστε όσοι σας δίνουν προσφορά να είναι οι ίδιοι που φτιάχνουν και τοποθετούν.')}</p>
  </div>
 </div>
</section>

<section class="sec" style="padding-top:0">
 <div class="wrap">
  <div class="sec-h"><h2 class="rv">{x('What we stand for. <span class="mute">In practice.</span>','Οι αρχές μας. <span class="mute">Στην πράξη.</span>')}</h2><p class="rv d1">{x('Three things our clients tell us they come back for.','Τρία πράγματα για τα οποία οι πελάτες μας επιστρέφουν.')}</p></div>
  <div class="vals">
   <div class="rv"><p class="mono">01</p><h3>{x('Every job matters','Κάθε δουλειά μετράει')}</h3><p>{x('A single sticker gets the same care as a building wrap. That is how we have kept clients for decades.','Ένα αυτοκόλλητο έχει την ίδια φροντίδα με μια επένδυση κτιρίου. Έτσι κρατάμε πελάτες για δεκαετίες.')}</p></div>
   <div class="rv d1"><p class="mono">02</p><h3>{x('One team, one roof','Μία ομάδα, μία στέγη')}</h3><p>{x('Design, print, cutting and fitting in one place means fewer hand-offs and fewer surprises.','Σχεδιασμός, εκτύπωση, κοπή και τοποθέτηση στο ίδιο σημείο σημαίνει λιγότερες μεταβιβάσεις και λιγότερες εκπλήξεις.')}</p></div>
   <div class="rv d2"><p class="mono">03</p><h3>{x('On the date we agreed','Την ημερομηνία που συμφωνήσαμε')}</h3><p>{x('Openings, launches and expos do not move. We plan production and installation around your date.','Εγκαίνια, παρουσιάσεις και εκθέσεις δεν μετακινούνται. Σχεδιάζουμε παραγωγή και τοποθέτηση γύρω από τη δική σας ημερομηνία.')}</p></div>
  </div>
 </div>
</section>

<section class="dark">
 <div class="wrap sec" style="padding-bottom:clamp(56px,6vw,96px)">
  <p class="label rv" style="margin-bottom:28px">{x('The facility','Οι εγκαταστάσεις')}</p>
  <p class="two rv d1">{x('2,400 m² in Agios Sylas. <span>Large-surface printers, CNC machines and a finishing floor, matched to every material we work with.</span>','2.400 m² στον Άγιο Σύλλα. <span>Εκτυπωτές μεγάλων επιφανειών, μηχανήματα CNC και χώρος φινιρίσματος, για κάθε υλικό με το οποίο δουλεύουμε.</span>')}</p>
  <div class="tl">
   <div class="rv"><b>1987</b><div><h3>{x('The Group is founded','Ίδρυση του Ομίλου')}</h3><p>{x('Phil-Andreou starts in Limassol and grows into a group of companies.','Η Phil-Andreou ξεκινά στη Λεμεσό και εξελίσσεται σε όμιλο εταιρειών.')}</p></div></div>
   <div class="rv"><b>{x('Large format','Μεγάλο μέγεθος')}</b><div><h3>{x('A pioneer on the island','Πρωτοπόροι στο νησί')}</h3><p>{x('Among the first in Cyprus to bring large-format digital print to brands and builders.','Από τους πρώτους στην Κύπρο που έφεραν την ψηφιακή εκτύπωση μεγάλου μεγέθους σε εταιρείες και κατασκευαστές.')}</p></div></div>
   <div class="rv"><b>{x('Today','Σήμερα')}</b><div><h3>{x('17 product lines, one team','17 κατηγορίες, μία ομάδα')}</h3><p>{x('From acrylic and displays to building wraps, made and installed in-house across Cyprus.','Από ακρυλικά και συστήματα προβολής μέχρι επενδύσεις κτιρίων, με εσωτερική παραγωγή και τοποθέτηση σε όλη την Κύπρο.')}</p></div></div>
  </div>
 </div>
 <div class="wash" aria-hidden="true"></div>
</section>

<section class="sec" style="padding-top:clamp(56px,6vw,96px)">
 <div class="wrap">
  <div class="sec-h"><h2 class="rv">{x('Made here. <span class="mute">Fitted by us.</span>','Φτιαγμένο εδώ. <span class="mute">Τοποθετημένο από εμάς.</span>')}</h2><p class="rv d1">{x('Every piece starts as a file on our screens and ends on your wall, window or building.','Κάθε κομμάτι ξεκινά ως αρχείο στις οθόνες μας και καταλήγει στον τοίχο, τη βιτρίνα ή το κτίριό σας.')}</p></div>
  <div class="duo">
   <div class="rvp">{p.img('cnc', x('CNC machine cutting a sheet in the facility','Μηχάνημα CNC κόβει φύλλο στις εγκαταστάσεις'), '(max-width:640px) 100vw, 56vw')}</div>
   <div class="rvp d1">{p.img('frosted', x('Frosted glass film installed in an office','Μεμβράνη αμμοβολής σε γραφείο'), '(max-width:640px) 100vw, 44vw')}</div>
  </div>
 </div>
</section>
{cta_band(p, x('Let us make it real.','Ας το κάνουμε πραγματικότητα.'), x('Tell us about your project. We reply with a clear price and a proof.','Πείτε μας για το έργο σας. Απαντάμε με σαφή τιμή και δοκίμιο.'))}'''
    return layout(p, x('About us · Phil-Andreou Signs &amp; Digital Printing','Η εταιρεία · Phil-Andreou Signs &amp; Digital Printing'),
                  x('Part of the Phil-Andreou Group since 1987. A 2,400 m² print and signage facility in Limassol, working across Cyprus.','Μέλος του Ομίλου Phil-Andreou από το 1987. Εγκαταστάσεις εκτυπώσεων και σήμανσης 2.400 m² στη Λεμεσό.'),
                  body, 'about', preload='stand-kit')

# ---------------- Services overview ----------------
def services(p):
    x = p.x
    rows = ''.join(f'''<article class="svr rv">
  <span class="n">{i+1:02d}</span>
  <div><h3><a class="stretch" href="{p.u('services/'+s['slug']+'.html')}">{x(*s['name'])}</a></h3><p>{x(*s['lead'])}</p><ul>{''.join(f'<li>{x(*pr[0])}</li>' for pr in s['products'][:4])}</ul></div>
  <div class="im">{p.img(s['img'], x(*s['name']), '(max-width:1080px) 100vw, 40vw')}<span class="go" aria-hidden="true">{ICON('ur')}</span></div>
 </article>''' for i, s in enumerate(SERVICES))
    AR = '<svg class="ic ar"><use href="#i-ur"/></svg>'
    table = ''.join(f'<a class="row" href="{p.u("services/"+sv+".html")}"><b class="nm" style="font-weight:inherit">{x(*n)}</b><span>{x(*c)}</span>{AR}</a>' for n,c,sv in PRODUCTS)
    table += f'<a class="row ask" href="{p.u("contact.html")}"><b class="nm" style="font-weight:inherit">{x("Something else?","Κάτι άλλο;")}</b><span>{x("Ask us","Ρωτήστε μας")}</span>{AR}</a>'
    body = page_hero(p, [(p.u('index.html'), x('Home','Αρχική'))], x('Services','Υπηρεσίες'),
        x(['You name it.', '<em>We print it.</em>'], ['Πείτε το.', '<em>Το τυπώνουμε.</em>']),
        x('Four specialist services and seventeen product lines, all made in our own facility and installed by our own team.','Τέσσερις εξειδικευμένες υπηρεσίες και δεκαεπτά κατηγορίες προϊόντων, όλα στις δικές μας εγκαταστάσεις και με τοποθέτηση από τη δική μας ομάδα.'),
        acts=btn(p.u('contact.html'), x('Get a quote','Ζητήστε προσφορά'))+btn(TELH, CALL(p), 'l', 'phone')+NOTE(p))
    body += f'''
<section class="sec" style="padding-top:clamp(56px,6vw,96px)">
 <div class="wrap"><div class="svl">{rows}</div></div>
</section>
<section class="sec" style="padding-top:0">
 <div class="wrap">
  <div class="list-h"><h3 class="rv">{x('Everything we make','Όλα όσα φτιάχνουμε')}</h3><p class="mono rv d1" style="color:var(--ink-3)">{x('17 product lines','17 κατηγορίες')}</p></div>
  <div class="table" data-st>{table}</div>
 </div>
</section>
{process(p)}
{faq(p, [(x(*q), x(*a)) for q,a in HOME_FAQ])}'''
    return layout(p, x('Services · Phil-Andreou Signs &amp; Digital Printing','Υπηρεσίες · Phil-Andreou Signs &amp; Digital Printing'),
                  x('Acrylic, installations, exhibition and display solutions and large format printing in Limassol, Cyprus.','Ακρυλικά, τοποθετήσεις, λύσεις εκθέσεων και προβολής και εκτυπώσεις μεγάλου μεγέθους στη Λεμεσό.'), body, 'services')

def process(p):
    x = p.x
    st = [(('Brief','Ενημέρωση'),('Tell us the size, place and date','Μέγεθος, σημείο και ημερομηνία'),('Send what you have. We ask the right questions about use, location and lifetime.','Στείλτε ό,τι έχετε. Κάνουμε τις σωστές ερωτήσεις για χρήση, σημείο και διάρκεια.')),
          (('Proof','Δοκίμιο'),('See it before we print it','Το βλέπετε πριν το τυπώσουμε'),('A clear price and a visual proof to approve. Nothing goes to print without your yes.','Σαφής τιμή και οπτικό δοκίμιο για έγκριση. Τίποτα δεν τυπώνεται χωρίς το ναι σας.')),
          (('Production','Παραγωγή'),('Made in our facility','Στις εγκαταστάσεις μας'),('Printed, cut and finished in-house on machines matched to the material.','Εκτύπωση, κοπή και φινίρισμα εσωτερικά, σε μηχανήματα για κάθε υλικό.')),
          (('Installation','Τοποθέτηση'),('Fitted on the agreed date','Την ημερομηνία που συμφωνήσαμε'),('Our own technicians install it anywhere in Cyprus, and leave the site clean.','Οι τεχνικοί μας το τοποθετούν σε όλη την Κύπρο και αφήνουν τον χώρο καθαρό.'))]
    cols = ''.join(f'<div class="rv{" d"+str(i) if i else ""}"><p class="mono">{i+1:02d} · {x(*a)}</p><h3>{x(*b)}</h3><p>{x(*c)}</p></div>' for i,(a,b,c) in enumerate(st))
    return f'''<section class="dark">
 <div class="wrap sec" style="padding-bottom:clamp(56px,6vw,96px)">
  <p class="label rv" style="margin-bottom:28px">{x('How we work','Πώς δουλεύουμε')}</p>
  <p class="two rv d1">{x('One team from file to fitting. <span>Nothing gets lost between suppliers.</span>','Μία ομάδα, από το αρχείο μέχρι την τοποθέτηση. <span>Τίποτα δεν χάνεται ανάμεσα σε προμηθευτές.</span>')}</p>
  <div class="steps4">{cols}</div>
 </div>
 <div class="wash" aria-hidden="true"></div>
</section>'''

# ---------------- Service page ----------------
def other_cards(p, others):
    """The homepage service card design, reused as a static row of the other services."""
    x = p.x
    out = []
    for i, o in enumerate(others):
        tags = [t.strip() for t in re.split(r',| and | και ', x(*o['short'])) if t.strip()][:3]
        tags = [t[0].upper() + t[1:] for t in tags]
        out.append(f'''<article class="card{' dk' if i == 1 else ''} rv{' d'+str(i) if i else ''}"><div class="card-in">
 <div class="card-ph">{p.img(o['img'], x(*o['name']), '(max-width:900px) 90vw, 33vw')}</div>
 <div class="card-tx"><h3>{x(*o['name'])}</h3><p>{x(*o['lead'])}</p><ul>{''.join(f'<li>{t}</li>' for t in tags)}</ul>
 <a class="card-go stretch" href="{p.u('services/'+o['slug']+'.html')}">{x('Explore','Δείτε περισσότερα')}<i>{ICON('ur')}</i></a></div></div></article>''')
    return ''.join(out)

def sv_hero(p, s):
    """Service hero: text column on paper, full-height photo bleeding to the right edge, quiet facts, sibling service tabs."""
    x = p.x
    crumbs = f'<a href="{p.u("index.html")}">{x("Home","Αρχική")}</a><i>/</i><a href="{p.u("services.html")}">{x("Services","Υπηρεσίες")}</a><i>/</i><span aria-current="page">{x(*s["name"])}</span>'
    lines = s['lines'][0 if p.lang == 'en' else 1]
    h1 = ''.join(f'<span class="ln" style="--n:{i}"><span>{l}</span></span>' for i, l in enumerate(lines))
    facts = ''.join(f'<div style="--n:{i}"><dt>{x(*a)}</dt><dd>{x(*b)}</dd></div>' for i, (a, b) in enumerate(s['specs'][:2]))
    tabs = ''.join(f'<a href="{p.u("services/"+o["slug"]+".html")}"{" class=\"on\" aria-current=\"page\"" if o is s else ""}>{x(*o["name"])}</a>' for o in SERVICES)
    return f'''<section class="sv-hero">
 <div class="sv-txt">
  <nav class="crumb" aria-label="{x('Breadcrumb','Διαδρομή')}">{crumbs}</nav>
  <div class="sv-mid">
   <p class="sv-k"><i></i>{x(*s['short'])}</p>
   <h1 class="lr">{h1}</h1>
   <p class="sv-lead">{x(*s['lead'])}</p>
   <div class="sv-acts">
    <a class="pill" href="#quote"><span>{x('Get a quote','Ζητήστε προσφορά')}</span><b>{ICON('ur')}</b></a>
    <a class="sv-tel" href="{TELH}"><small>{x('Or call','Ή καλέστε')}</small>25 865 000</a>
   </div>
   {NOTE(p, 'sv-qn')}
  </div>
  <dl class="sv-facts">{facts}</dl>
 </div>
 <div class="sv-ph" data-px><div class="pg-in"><div class="pg-px">{p.img(s['hero'], x(*s['name']), "(max-width:900px) 100vw, 56vw", eager=True)}</div></div></div>
</section>
<nav class="sv-tabs" aria-label="{x('Services','Υπηρεσίες')}"><div class="wrap"><span class="mono">{x('Services','Υπηρεσίες')}</span><div>{tabs}</div></div></nav>'''

def service(p, s):
    x = p.x
    prods = ''.join(f'<div class="rv{" d"+str(i%3) if i%3 else ""}"><p class="mono">{i+1:02d}</p><h3>{x(*n)}</h3><p>{x(*d)}</p></div>' for i,(n,d) in enumerate(s['products']))
    spec = ''.join(f'<div><b>{x(*a)}</b><span>{x(*b)}</span></div>' for a,b in s['specs'])
    gal = ''.join(f'<div class="g rvp{" d1" if i%2 else ""}">{p.img(k, x(*s["name"]), "(max-width:640px) 100vw, 60vw")}</div>' for i,k in enumerate(s['gallery'][:4]))
    rel = [pr for pr in PROJECTS if pr['svc'] == s['slug']][:3]
    if len(rel) < 3: rel += [pr for pr in PROJECTS if pr not in rel][:3-len(rel)]
    others = [o for o in SERVICES if o is not s]
    body = sv_hero(p, s)
    body += f'''
<section class="sec">
 <div class="wrap split">
  <p class="label rv">{x('Overview','Επισκόπηση')}</p>
  <div><p class="big-p rv">{x(*s['intro'])}</p></div>
 </div>
</section>
<section class="sec" style="padding-top:0">
 <div class="wrap">
  <div class="sec-h"><h2 class="rv">{x('What we make','Τι φτιάχνουμε')}</h2><p class="rv d1">{x('Every piece is quoted, proofed and made to your size.','Κάθε κομμάτι κοστολογείται, ελέγχεται με δοκίμιο και φτιάχνεται στις διαστάσεις σας.')}</p></div>
  <div class="prod">{prods}</div>
 </div>
</section>
<section class="sec" style="padding-top:0">
 <div class="wrap">
  <div class="gal">{gal}</div>
 </div>
</section>
<section class="sec" style="padding-top:0">
 <div class="wrap split">
  <p class="label rv">{x('Details','Λεπτομέρειες')}</p>
  <div class="spec rv d1">{spec}</div>
 </div>
</section>
{process(p)}
<section class="sec" style="padding-top:clamp(56px,6vw,96px)">
 <div class="wrap">
  <div class="sec-h"><h2 class="rv">{x('Related work','Σχετικά έργα')}</h2><p class="rv d1">{btn(p.u('work.html')+'?s='+s['slug'], x('All projects','Όλα τα έργα'), 'l', 'arrow', after=True)}</p></div>
  <div class="pj-g three" data-st>{''.join(proj_card(p, pr, '(max-width:640px) 100vw, 33vw', True) for pr in rel)}</div>
 </div>
</section>
{quote_section(p, s['slug'], s['name'])}
{faq(p, [(x(*q), x(*a)) for q,a in s['faq']])}
<section class="sec oth" style="padding-top:0">
 <div class="wrap">
  <div class="oth-h"><div><p class="label rv">{x('Other services','Άλλες υπηρεσίες')}</p><h2 class="rv d1">{x('One team for the <span class="mute">whole job.</span>','Μία ομάδα για <span class="mute">όλη τη δουλειά.</span>')}</h2></div>
   <a class="pill rv d2" href="{p.u('services.html')}"><span>{x('All services','Όλες οι υπηρεσίες')}</span><b>{ICON('ur')}</b></a></div>
  <div class="oth-g">{other_cards(p, others)}</div>
 </div>
</section>'''
    return layout(p, f"{x(*s['name'])} · Phil-Andreou Signs &amp; Digital Printing", x(*s['lead']), body, 'services', preload=s['hero'],
                  schema={"@context":"https://schema.org","@type":"Service","name":x(*s['name']),"provider":{"@type":"LocalBusiness","name":"Phil-Andreou Signs & Digital Printing Solutions"},"areaServed":"Cyprus"})

# ---------------- Work ----------------
def work(p):
    x = p.x
    cnt = {s['slug']: sum(1 for pr in PROJECTS if pr['svc'] == s['slug']) for s in SERVICES}
    flt = f'<button type="button" data-f="all" aria-pressed="true">{x("All","Όλα")}<span>{len(PROJECTS)}</span></button>' + ''.join(
        f'<button type="button" data-f="{s["slug"]}" aria-pressed="false">{x(*s["name"])}<span>{cnt[s["slug"]]}</span></button>' for s in SERVICES)
    body = page_hero(p, [(p.u('index.html'), x('Home','Αρχική'))], x('Our work','Έργα'),
        x(['Seen all', 'over <em>Cyprus.</em>'], ['Σε όλη', 'την <em>Κύπρο.</em>']),
        x('Facades, fleets, hoardings, stands and interiors. A selection of projects designed, printed and installed by our team.','Προσόψεις, στόλοι, περιφράξεις, περίπτερα και εσωτερικοί χώροι. Μια επιλογή έργων που σχεδίασε, τύπωσε και τοποθέτησε η ομάδα μας.'))
    body += f'''
<section class="sec" style="padding-top:clamp(40px,4vw,64px)">
 <div class="wrap">
  <div class="flt rv" role="group" aria-label="{x('Filter projects by service','Φιλτράρισμα έργων ανά υπηρεσία')}">{flt}</div>
  <div class="pj-g">{''.join(proj_card(p, pr) for pr in PROJECTS)}</div>
 </div>
</section>
{cta_band(p, x('Your project next?','Το δικό σας έργο;'), x('Tell us about it. We reply with a clear price and a proof.','Πείτε μας γι αυτό. Απαντάμε με σαφή τιμή και δοκίμιο.'))}'''
    return layout(p, x('Our work · Phil-Andreou Signs &amp; Digital Printing','Έργα · Phil-Andreou Signs &amp; Digital Printing'),
                  x('Projects by Phil-Andreou: facades, hoardings, vehicle wraps, exhibition stands and interiors across Cyprus.','Έργα της Phil-Andreou: προσόψεις, περιφράξεις, επενδύσεις οχημάτων, περίπτερα και εσωτερικοί χώροι σε όλη την Κύπρο.'), body, 'work')

def project(p, pr):
    x = p.x
    s = SV[pr['svc']]
    i = PROJECTS.index(pr); nx = PROJECTS[(i+1) % len(PROJECTS)]
    meta = f'''<div class="meta rv">
   <div><b>{x('Client','Πελάτης')}</b><span>{x(*pr['client'])}</span></div>
   <div><b>{x('Service','Υπηρεσία')}</b><span><a href="{p.u('services/'+s['slug']+'.html')}">{x(*s['name'])}</a></span></div>
   <div><b>{x('Location','Τοποθεσία')}</b><span>{x(*pr['loc'])}</span></div>
   <div><b>{x('Scope','Εύρος')}</b><span>{x(*pr['scope'])}</span></div>
  </div>'''
    gal = ''.join(f'<div class="g rvp{" d1" if j%2 else ""}">{p.img(k, x(*pr["title"]), "(max-width:640px) 100vw, 60vw")}</div>' for j,k in enumerate(pr['imgs'][1:]))
    body = page_hero(p, [(p.u('index.html'), x('Home','Αρχική')), (p.u('work.html'), x('Our work','Έργα'))], x(*pr['title']),
        [x(*pr['title'])], x(*pr['summary']), pr['imgs'][0], x(*pr['title'])).replace('class="pg-hero"','class="pg-hero sm"',1)
    body += f'''
<section class="sec" style="padding-top:clamp(48px,5vw,80px)">
 <div class="wrap">
  {meta}
  <div class="story" style="margin-top:clamp(64px,7vw,112px)">
   <h2 class="rv">{x('The brief','Το ζητούμενο')}</h2><p class="big-p rv d1">{x(*pr['brief'])}</p>
   <h2 class="rv">{x('What we did','Τι κάναμε')}</h2><p class="big-p rv d1">{x(*pr['work'])}</p>
   <h2 class="rv">{x('The result','Το αποτέλεσμα')}</h2><p class="big-p rv d1">{x(*pr['result'])}</p>
  </div>
 </div>
</section>
{f'<section class="sec" style="padding-top:0"><div class="wrap"><div class="gal">{gal}</div></div></section>' if gal else ''}
{quote_section(p, s['slug'], None).replace(x('Get a quote.','Ζητήστε προσφορά.'), x('Need something similar?','Χρειάζεστε κάτι παρόμοιο;'), 1)}
<section style="padding-bottom:clamp(40px,4vw,64px)">
 <div class="wrap">
  <a class="next" href="{p.u('work/'+nx['slug']+'.html')}"><span class="mono">{x('Next project','Επόμενο έργο')}</span><b>{x(*nx['title'])}</b><span class="nx-im">{p.img(nx['imgs'][0], '', '420px')}</span></a>
 </div>
</section>'''
    return layout(p, f"{x(*pr['title'])} · {x('Our work','Έργα')} · Phil-Andreou", x(*pr['summary']), body, 'work', preload=pr['imgs'][0],
                  schema={"@context":"https://schema.org","@type":"CreativeWork","name":x(*pr['title']),"description":x(*pr['summary']),"creator":{"@type":"Organization","name":"Phil-Andreou Signs & Digital Printing Solutions"}})

# ---------------- News ----------------
def news(p):
    x = p.x
    f, rest = POSTS[0], POSTS[1:]
    feat = f'''<article class="nw-f rv">
  <div class="im">{p.img(f['img'], x(*f['title']), '(max-width:1080px) 100vw, 58vw')}</div>
  <div><div class="nw-m"><span>{x(*f['cat'])}</span><span>{fmt_date(p,f['date'])}</span><span>{f['mins']} {x('min read','λεπτά')}</span></div>
   <h2><a class="stretch" href="{p.u('news/'+f['slug']+'.html')}">{x(*f['title'])}</a></h2><p>{x(*f['dek'])}</p></div>
 </article>'''
    rows = ''.join(f'''<article class="nw-r rv"><span class="mono">{fmt_date(p,po['date'])}</span><h3><a href="{p.u('news/'+po['slug']+'.html')}">{x(*po['title'])}</a></h3><span class="mono cat">{x(*po['cat'])}</span>{ICON('ur')}</article>''' for po in rest)
    body = page_hero(p, [(p.u('index.html'), x('Home','Αρχική'))], x('News','Νέα'),
        x(['Notes from', 'the <em>print floor.</em>'], ['Σημειώσεις από', 'το <em>τυπογραφείο.</em>']),
        x('Guides, ideas and news on signage, displays and large-format print in Cyprus.','Οδηγοί, ιδέες και νέα για σήμανση, συστήματα προβολής και εκτυπώσεις μεγάλου μεγέθους στην Κύπρο.'))
    body += f'''
<section class="sec" style="padding-top:clamp(48px,5vw,80px)">
 <div class="wrap">{feat}<div class="nw-l">{rows}</div></div>
</section>'''
    return layout(p, x('News · Phil-Andreou Signs &amp; Digital Printing','Νέα · Phil-Andreou Signs &amp; Digital Printing'),
                  x('Guides and news on signage, displays and large-format printing in Cyprus.','Οδηγοί και νέα για σήμανση, συστήματα προβολής και εκτυπώσεις στην Κύπρο.'), body, 'news')

def post(p, po):
    x = p.x
    prose = ''.join(f'<h2>{x(b[1],b[2])}</h2>' if b[0]=='h' else f'<p>{x(b[1],b[2])}</p>' for b in po['body'])
    more = [o for o in POSTS if o is not po]
    rows = ''.join(f'''<article class="nw-r rv"><span class="mono">{fmt_date(p,o['date'])}</span><h3><a href="{p.u('news/'+o['slug']+'.html')}">{x(*o['title'])}</a></h3><span class="mono cat">{x(*o['cat'])}</span>{ICON('ur')}</article>''' for o in more)
    body = f'''<section class="pg-hero">
 <div class="wrap">
  <div class="art-h">
   <nav class="crumb" aria-label="{x('Breadcrumb','Διαδρομή')}"><a href="{p.u('index.html')}">{x('Home','Αρχική')}</a><i>/</i><a href="{p.u('news.html')}">{x('News','Νέα')}</a><i>/</i><span aria-current="page">{x(*po['cat'])}</span></nav>
   <h1 class="lr"><span class="ln"><span>{x(*po['title'])}</span></span></h1>
   <div class="pg-side" style="padding:0"><p class="dek">{x(*po['dek'])}</p><div class="nw-m" style="margin-top:28px"><span>{fmt_date(p,po['date'])}</span><span>{po['mins']} {x('min read','λεπτά ανάγνωσης')}</span></div></div>
  </div>
  <div class="art-im rvp">{p.img(po['img'], x(*po['title']), '(max-width:1200px) 100vw, 1200px', eager=True)}</div>
  <article class="art prose rv">{prose}
   <div class="share"><span class="mono" style="color:var(--ink-3)">{x('Have a project in mind?','Έχετε κάποιο έργο στο μυαλό σας;')}</span>{btn(p.u('contact.html'), x('Get a quote','Ζητήστε προσφορά'))}</div>
  </article>
 </div>
</section>
<section class="sec" style="padding-top:clamp(40px,4vw,64px)">
 <div class="wrap"><p class="label rv" style="margin-bottom:24px">{x('More to read','Διαβάστε επίσης')}</p><div class="nw-l" style="margin-top:0">{rows}</div></div>
</section>'''
    return layout(p, f"{x(*po['title'])} · Phil-Andreou", x(*po['dek']), body, 'news', preload=po['img'],
                  schema={"@context":"https://schema.org","@type":"Article","headline":x(*po['title']),"datePublished":po['date'],"publisher":{"@type":"Organization","name":"Phil-Andreou Signs & Digital Printing Solutions"}})

# ---------------- Contact ----------------
def contact(p):
    x = p.x
    body = page_hero(p, [(p.u('index.html'), x('Home','Αρχική'))], x('Contact','Επικοινωνία'),
        x(['Tell us what', 'you have <em>in mind.</em>'], ['Πείτε μας τι', 'έχετε <em>στο μυαλό σας.</em>']),
        x('Two short steps. Attach artwork if you have it, and we come back with a price and a proof within one working day. Free, with no obligation.','Δύο σύντομα βήματα. Επισυνάψτε αρχεία αν έχετε, και επανερχόμαστε με τιμή και δοκίμιο μέσα σε μία εργάσιμη ημέρα. Δωρεάν, χωρίς δέσμευση.'))
    body += f'''
<section class="sec" style="padding-top:clamp(48px,5vw,80px)">
 <div class="wrap ct">
  <div>
   <p class="label rv" style="margin-bottom:24px">{x('Talk to us','Μιλήστε μας')}</p>
   {contact_rows(p)}
   <div class="g-rev rv d2" style="margin-top:36px"><span class="g">{GOOGLE_G}</span><span><span class="st">{x('5.0','5,0')}<i>{'<svg viewBox="0 0 24 24"><use href="#i-star"/></svg>'*5}</i></span><small>{x('10 Google reviews','10 κριτικές Google')}</small></span></div>
  </div>
  {quote_form(p)}
 </div>
</section>
{clients_row(p, 'ct-cl')}
<section class="sec" style="padding-top:0">
 <div class="wrap visit">
  <div class="rvp">{p.img('facility', x('Aerial view of the facility in Agios Sylas','Αεροφωτογραφία των εγκαταστάσεων στον Άγιο Σύλλα'), '(max-width:1080px) 100vw, 60vw')}</div>
  <div class="rv d1"><p class="label" style="margin-bottom:20px">{x('Visit the facility','Επισκεφθείτε μας')}</p><p class="big-p">{x('Alpeon 4, Agios Sylas industrial area, 4193 Limassol.','Αλπέων 4, βιομηχανική περιοχή Αγίου Σύλλα, 4193 Λεμεσός.')}</p><div class="pg-acts">{btn(MAPS, x('Get directions','Οδηγίες'), 'r', 'pin', extra=' target="_blank" rel="noopener"')}</div></div>
 </div>
</section>'''
    return layout(p, x('Contact · Phil-Andreou Signs &amp; Digital Printing','Επικοινωνία · Phil-Andreou Signs &amp; Digital Printing'),
                  x('Request a quote for signage, displays or large-format printing. Call +357 25 865 000 or send the enquiry form.','Ζητήστε προσφορά για σήμανση, συστήματα προβολής ή εκτυπώσεις. Καλέστε +357 25 865 000 ή στείλτε τη φόρμα.'), body, 'contact', mbar=False)

# ---------------- Utility ----------------
def utility(p, kind):
    x = p.x
    if kind == '404':
        n, h, t = '404', x('This page has moved or no longer exists.','Η σελίδα μετακινήθηκε ή δεν υπάρχει πια.'), x('The link may be old. Try one of these instead.','Ο σύνδεσμος ίσως είναι παλιός. Δοκιμάστε κάποιο από τα παρακάτω.')
        acts = btn(p.u('index.html'), x('Back to home','Αρχική'), 'r', 'arrow-l') + btn(p.u('services.html'), x('Services','Υπηρεσίες'), 'l', 'arrow', after=True) + btn(p.u('contact.html'), x('Contact','Επικοινωνία'), 'l', 'arrow', after=True)
        title = x('Page not found · Phil-Andreou','Η σελίδα δεν βρέθηκε · Phil-Andreou')
    else:
        return thanks(p)
    body = f'''<section class="u-hero">
 <div class="wrap">
  <p class="n lr"><span class="ln"><span>{n}</span></span></p>
  <div class="pg-side"><h1>{h}</h1><p>{t}</p><div class="pg-acts">{acts}</div></div>
 </div>
</section>'''
    return layout(p, title, t, body, '', noindex=True)

def thanks(p):
    x = p.x
    steps = [(x('Within one working day','Μέσα σε μία εργάσιμη ημέρα'), x('We review your request','Εξετάζουμε το αίτημά σας'), x('A member of the team reads it and calls or emails you if anything needs clarifying.','Κάποιος από την ομάδα το διαβάζει και σας καλεί ή σας στέλνει email αν χρειάζεται διευκρίνιση.')),
             (x('Then','Στη συνέχεια'), x('You get a price and a proof','Λαμβάνετε τιμή και δοκίμιο'), x('A clear written price and a visual proof. Nothing is printed until you approve it.','Σαφή γραπτή τιμή και οπτικό δοκίμιο. Τίποτα δεν τυπώνεται χωρίς την έγκρισή σας.')),
             (x('On the agreed date','Την ημερομηνία που συμφωνήσαμε'), x('We make and fit it','Το φτιάχνουμε και το τοποθετούμε'), x('Produced in our Limassol facility and installed by our own team anywhere in Cyprus.','Παραγωγή στις εγκαταστάσεις μας στη Λεμεσό και τοποθέτηση από τη δική μας ομάδα σε όλη την Κύπρο.'))]
    st = ''.join(f'<div class="rv{" d"+str(i) if i else ""}"><p class="mono">{a}</p><h3>{b}</h3><p>{c}</p></div>' for i,(a,b,c) in enumerate(steps))
    picks = [PJ[k] for k in ('appliance-store-facade','trade-show-stands','beach-bar-bus-wrap')]
    body = f'''<section class="ty">
 <div class="wrap">
  <p class="label ty-k">{x('Request received','Το αίτημα ελήφθη')}</p>
  <h1 class="lr"><span class="ln" style="--n:0"><span>{x('Thank you.','Ευχαριστούμε.')}</span></span><span class="ln" style="--n:1"><span><em>{x('Your request is in.','Λάβαμε το αίτημά σας.')}</em></span></span></h1>
  <div class="ty-g">
   <p class="ty-lead">{x('We reply within one working day with a price and a proof. If it is urgent, call or message us now and mention your request.','Απαντάμε μέσα σε μία εργάσιμη ημέρα με τιμή και δοκίμιο. Αν είναι επείγον, καλέστε μας ή στείλτε μήνυμα τώρα και αναφέρετε το αίτημά σας.')}</p>
   <div class="pg-acts ty-acts">{btn(TELH, CALL(p), 'r', 'phone')}{btn(WAH(p), 'WhatsApp', 'l', 'chat', extra=' target="_blank" rel="noopener"')}</div>
  </div>
 </div>
</section>
<section class="sec" style="padding-top:clamp(56px,6vw,96px)">
 <div class="wrap">
  <p class="label rv" style="margin-bottom:28px">{x('What happens next','Τι ακολουθεί')}</p>
  <div class="nx3">{st}</div>
 </div>
</section>
<section class="sec" style="padding-top:0">
 <div class="wrap">
  <div class="sec-h"><h2 class="rv">{x('While you wait','Στο μεταξύ')}</h2><p class="rv d1">{btn(p.u('work.html'), x('All projects','Όλα τα έργα'), 'l', 'arrow', after=True)}</p></div>
  <div class="pj-g three" data-st>{''.join(proj_card(p, pr, '(max-width:640px) 100vw, 33vw', True) for pr in picks)}</div>
 </div>
</section>'''
    return layout(p, x('Thank you · Phil-Andreou','Ευχαριστούμε · Phil-Andreou'), x('Your request is in.','Λάβαμε το αίτημά σας.'), body, '', noindex=True)

LEGAL = {
 'privacy': (('Privacy policy','Πολιτική απορρήτου'), [
   (('Who we are','Ποιοι είμαστε'),('Phil-Andreou Signs &amp; Digital Printing Solutions, Alpeon 4, Agios Sylas, 4193 Limassol, Cyprus, is responsible for the personal data collected through this website. Contact: info@phil-andreou.com, +357 25 865 000.','Η Phil-Andreou Signs &amp; Digital Printing Solutions, Αλπέων 4, Άγιος Σύλλας, 4193 Λεμεσός, Κύπρος, είναι υπεύθυνη για τα προσωπικά δεδομένα που συλλέγονται μέσω αυτού του ιστότοπου. Επικοινωνία: info@phil-andreou.com, +357 25 865 000.')),
   (('What we collect','Τι συλλέγουμε'),('When you send the enquiry form we receive your name, phone, email, company and the details and files you choose to share. We use them only to answer your request and prepare a quote.','Όταν στέλνετε τη φόρμα λαμβάνουμε το όνομα, το τηλέφωνο, το email, την εταιρεία σας και τις λεπτομέρειες και τα αρχεία που επιλέγετε να μοιραστείτε. Τα χρησιμοποιούμε μόνο για να απαντήσουμε στο αίτημά σας και να ετοιμάσουμε προσφορά.')),
   (('How long we keep it','Για πόσο τα διατηρούμε'),('We keep enquiries for as long as needed to handle your request and any resulting order, and as required by Cypriot law for accounting records.','Διατηρούμε τα αιτήματα για όσο χρειάζεται για τη διεκπεραίωση του αιτήματος και της παραγγελίας, και όσο απαιτεί η κυπριακή νομοθεσία για λογιστικά αρχεία.')),
   (('Your rights','Τα δικαιώματά σας'),('Under the GDPR you can ask to see, correct or delete your data, or object to its use. Write to info@phil-andreou.com. You can also complain to the Office of the Commissioner for Personal Data Protection in Cyprus.','Σύμφωνα με τον GDPR μπορείτε να ζητήσετε πρόσβαση, διόρθωση ή διαγραφή των δεδομένων σας, ή να αντιταχθείτε στη χρήση τους. Γράψτε στο info@phil-andreou.com. Μπορείτε επίσης να υποβάλετε παράπονο στο Γραφείο του Επιτρόπου Προστασίας Δεδομένων Προσωπικού Χαρακτήρα.'))]),
 'terms': (('Terms of use','Όροι χρήσης'), [
   (('Using this website','Χρήση του ιστότοπου'),('The content of this website is for general information about our services. Prices and specifications are confirmed only in a written quote.','Το περιεχόμενο του ιστότοπου παρέχεται για γενική ενημέρωση σχετικά με τις υπηρεσίες μας. Τιμές και προδιαγραφές επιβεβαιώνονται μόνο με γραπτή προσφορά.')),
   (('Artwork you send','Αρχεία που στέλνετε'),('By sending artwork you confirm you have the right to use it. We use your files only to produce your order.','Στέλνοντας αρχεία επιβεβαιώνετε ότι έχετε δικαίωμα χρήσης τους. Χρησιμοποιούμε τα αρχεία σας μόνο για την παραγωγή της παραγγελίας σας.')),
   (('Photographs and trademarks','Φωτογραφίες και εμπορικά σήματα'),('Project photos show work produced by Phil-Andreou. Brand names and logos shown in them belong to their owners.','Οι φωτογραφίες έργων δείχνουν δουλειά της Phil-Andreou. Τα εμπορικά σήματα και λογότυπα που εμφανίζονται ανήκουν στους κατόχους τους.')),
   (('Governing law','Εφαρμοστέο δίκαιο'),('These terms are governed by the laws of the Republic of Cyprus.','Οι όροι διέπονται από το δίκαιο της Κυπριακής Δημοκρατίας.'))]),
 'cookies': (('Cookie policy','Πολιτική cookies'), [
   (('Our approach','Η προσέγγισή μας'),('This website does not use advertising or tracking cookies. It stores only your language choice in your browser, so the site opens in the language you picked.','Ο ιστότοπος δεν χρησιμοποιεί cookies διαφήμισης ή παρακολούθησης. Αποθηκεύει μόνο την επιλογή γλώσσας στο πρόγραμμα περιήγησής σας, ώστε ο ιστότοπος να ανοίγει στη γλώσσα που επιλέξατε.')),
   (('Third parties','Τρίτοι'),('Fonts are loaded from Google Fonts. Links to Google Maps open Google\'s own service, which has its own policy.','Οι γραμματοσειρές φορτώνονται από το Google Fonts. Οι σύνδεσμοι προς το Google Maps ανοίγουν την υπηρεσία της Google, που έχει τη δική της πολιτική.')),
   (('Changes','Αλλαγές'),('If we add analytics in the future, we will ask for your consent first and update this page.','Αν προσθέσουμε στατιστικά στο μέλλον, θα ζητήσουμε πρώτα τη συγκατάθεσή σας και θα ενημερώσουμε αυτή τη σελίδα.'))]),
}
def legal(p, key):
    x = p.x
    t, secs = LEGAL[key]
    toc = ''.join(f'<a href="#s{i}">{x(*h)}</a>' for i,(h,_) in enumerate(secs))
    prose = ''.join(f'<h2 id="s{i}">{x(*h)}</h2><p>{x(*b)}</p>' for i,(h,b) in enumerate(secs))
    body = page_hero(p, [(p.u('index.html'), x('Home','Αρχική'))], x(*t), [x(*t)], x('Plain-language summary of how we handle your information and this website.','Απλή περίληψη για το πώς χειριζόμαστε τα στοιχεία σας και τον ιστότοπο.')).replace('class="pg-hero"','class="pg-hero sm"',1)
    body += f'''
<section class="sec" style="padding-top:clamp(48px,5vw,80px)">
 <div class="wrap legal-g">
  <nav class="toc" aria-label="{x('On this page','Σε αυτή τη σελίδα')}">{toc}</nav>
  <div class="prose rv" style="max-width:720px">{prose}<p class="upd">{x('Last updated: December 2026. To be reviewed by the company before launch.','Τελευταία ενημέρωση: Δεκέμβριος 2026. Προς έλεγχο από την εταιρεία πριν τη δημοσίευση.')}</p></div>
 </div>
</section>'''
    return layout(p, f"{x(*t)} · Phil-Andreou", x(*t), body, '')
