"""Build /research/insurance-claim-help-<state>.html hub pages for yprivateai.com.
Usage: python state_claim_hubs.py <repo_root>
"""
import html, json, sys, os, re
from datetime import date

TODAY = "2026-11-30"
BASE = "https://yprivateai.com"
E = html.escape

STATES = {
"ohio": dict(
 name="Ohio", abbr="OH",
 title="Ohio Insurance Claim Help: Deadlines, Bad Faith, Complaints",
 desc="Free Ohio insurance claim help: the 15- and 21-day claim deadlines in Ohio Admin. Code 3901-1-54, Ohio's bad-faith standard, the one-year suit clause, and where to complain.",
 h1="Insurance claim help in Ohio",
 lead="If your home, auto or renters claim in Ohio was denied, underpaid or is stuck, the rules below are the ones that matter most. Ohio sets claim-handling deadlines by regulation, lets you sue for bad faith, and lets your policy shorten the time to sue to one year.",
 short="Ohio insurers must <strong>acknowledge a claim within 15 days</strong> and <strong>accept or deny within 21 days</strong> of receiving a properly executed proof of loss (Ohio Admin. Code 3901-1-54). A refusal to pay without <strong>reasonable justification</strong> is bad faith under <em>Zoppo v. Homestead</em> (1994). Most Ohio homeowners policies require suit <strong>within one year</strong> of the loss, and Ohio courts enforce that.",
 agency="Ohio Department of Insurance", phone="(800) 686-1526",
 complaint_url="https://insurance.ohio.gov/about-us/complaint-center/consumer-complaint-info",
 deadlines=[
  ("Acknowledge your claim","Within 15 days of notice. Paying in that window, or sending you the claim forms and instructions, also counts.","OAC 3901-1-54(F)(2)"),
  ("Answer your letters","Within 15 days when your communication reasonably calls for a reply.","OAC 3901-1-54(F)(3)"),
  ("Start investigating","Within 21 days of receiving notice of the claim.","OAC 3901-1-54"),
  ("Accept or deny","Within 21 days of receiving a properly executed proof of loss. If it needs more time, it must tell you in writing why.","OAC 3901-1-54(G)(1)"),
  ("Pay an agreed amount","Promptly after the claim is accepted and the amount is agreed; Ohio's unfair-practices rule treats failing to pay an agreed settlement within five days of receiving the agreement as an unfair practice.","OAC 3901-1-07"),
 ],
 badfaith="""<p>Ohio treats bad-faith claim handling as a <strong>tort</strong>, separate from the breach-of-contract claim. The test comes from the Ohio Supreme Court's decision in <em>Zoppo v. Homestead Insurance Co.</em>, 71 Ohio St.3d 552 (1994): an insurer fails to act in good faith when its refusal to pay is <strong>not predicated upon circumstances that furnish reasonable justification</strong>. You do not have to prove the insurer intended to harm you.</p>
<p>In practice, Ohio bad-faith cases turn on the investigation: whether the insurer looked at the evidence you gave it, whether it had a real reason for the denial or delay, and whether it can point to one now. That is why a dated record of what you sent and when matters more than any single argument.</p>""",
 suit="""<p>Ohio's general contract statute of limitations is longer, but <strong>your policy can shorten it</strong>. Most Ohio homeowners policies say suit must be started <strong>within one year after the loss</strong>, and the Ohio Supreme Court has enforced that clause as written (see the Ohio Supreme Court's decision in a Nationwide homeowners case, 2011-Ohio-4102). Ongoing negotiations do not stop the clock unless the insurer clearly waives it. Read the "Suit Against Us" condition in your policy today and put the date on your calendar.</p>""",
 pa="""<p>Public adjusters in Ohio must hold a certificate from the Ohio Department of Insurance under Revised Code Chapter 3951. Their contract form must be filed with the department, and the contract must <strong>conspicuously state the fee</strong> (Ohio Admin. Code 3901-1-24). We did not find a fixed percentage cap in Ohio's rule, so compare fees and read the contract before signing.</p>""",
 extra=[("How long does an Ohio insurer have to decide my claim?","21 days after it receives a properly executed proof of loss, under Ohio Admin. Code 3901-1-54(G)(1). If it needs more time, it must notify you in writing.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/appraisal.html","Appraisal and umpire","Resolving a dispute over the amount"),("/research/sworn-proof-of-loss.html","Sworn proof of loss","The document that starts Ohio's 21-day clock")],
 sources=[("Ohio Admin. Code 3901-1-54","https://codes.ohio.gov/ohio-administrative-code/rule-3901-1-54"),("Ohio Admin. Code 3901-1-07","https://codes.ohio.gov/ohio-administrative-code/rule-3901-1-7"),("Ohio Admin. Code 3901-1-24 (public adjusters)","https://codes.ohio.gov/ohio-administrative-code/rule-3901-1-24"),("Zoppo v. Homestead Ins. Co. (1994)","https://cases.justia.com/ohio/supreme-court-of-ohio/1994-ohio-461.pdf")],
),
"florida": dict(
 name="Florida", abbr="FL",
 title="Florida Insurance Claim Help: 60-Day Rule, Notice Deadlines, Complaints",
 desc="Free Florida insurance claim help: the 7- and 60-day deadlines in Fla. Stat. 627.70131, the 1-year notice rule, civil remedy notice, public adjuster fee caps and where to complain.",
 h1="Insurance claim help in Florida",
 lead="Florida has the most detailed property-claim statutes in the country, and they changed several times between 2021 and 2023. The rules below are the ones most likely to decide a homeowner's claim.",
 short="A Florida insurer must <strong>pay or deny a residential claim within 60 days</strong> after notice (Fla. Stat. 627.70131), with interest on late payments. You must give notice of a <strong>new or reopened claim within 1 year</strong> of the loss and a <strong>supplemental claim within 18 months</strong>. Before a bad-faith suit you must file a <strong>civil remedy notice</strong> and wait 60 days (Fla. Stat. 624.155).",
 agency="Florida Department of Financial Services, Division of Consumer Services", phone="(877) 693-5236",
 complaint_url="https://www.myfloridacfo.com/division/consumers/needourhelp",
 deadlines=[
  ("Acknowledge your communication","Within 7 calendar days.","Fla. Stat. 627.70131"),
  ("Begin investigating","Within 7 days after receiving proof-of-loss statements.","Fla. Stat. 627.70131"),
  ("Physical inspection","Completed within 30 days of receiving proof-of-loss statements.","Fla. Stat. 627.70131"),
  ("Pay or deny","Within 60 days after notice of an initial, reopened or supplemental residential claim, unless factors beyond the insurer's control prevent it. Late payments carry interest from the date of notice.","Fla. Stat. 627.70131"),
  ("Your notice deadline","New or reopened claim: 1 year from the date of loss. Supplemental claim: 18 months.","Fla. Stat. 627.70132"),
 ],
 badfaith="""<p>Florida's statutory bad-faith remedy is <strong>Fla. Stat. 624.155</strong>. It has a gate in front of it: you (or your lawyer) must file a <strong>civil remedy notice</strong> with the Department of Financial Services on its form, and the insurer then has <strong>60 days to cure</strong> by paying or fixing the violation. If it cures, no bad-faith action lies. A notice also may not be filed within 60 days after appraisal is invoked on a residential claim.</p>
<p>The 2022–2023 reforms also changed the economics of Florida claim suits, including ending one-way attorney's fees for most new policies. Talk to a Florida attorney before assuming fees will be paid by the insurer.</p>""",
 suit="""<p>Florida shortened and restructured property-insurance lawsuit deadlines in 2022 and 2023 and added a <strong>pre-suit notice</strong> step for residential property suits. Sources describe the current suit deadline differently depending on the policy date, so confirm it against the current text of Fla. Stat. 95.11 or with an attorney. Do not let the 1-year claim-notice deadline above lapse while you sort that out.</p>""",
 pa="""<p>Florida caps public adjuster fees on residential claims at <strong>20% of claim payments</strong>, and <strong>10%</strong> for claims arising from a declared state of emergency during the first year after the declaration. Fees on a reopened or supplemental claim are limited to 20% of the new payment. You can cancel a public adjuster contract <strong>without penalty within 10 days</strong> of signing (Fla. Stat. 626.854).</p>""",
 extra=[("Does Florida have free mediation for property claims?","Yes. The Department of Financial Services runs a residential property mediation program; contact the consumer line above to ask whether your claim qualifies.")],
 related=[("/research/florida-civil-remedy-notice.html","Florida civil remedy notice","The 60-day cure window"),("/research/florida-roof-matching.html","Florida roof matching","When the insurer must match shingles"),("/research/hurricane-named-storm-deductible.html","Hurricane deductible","How a percentage deductible is applied")],
 sources=[("Fla. Stat. 627.70131","https://www.flsenate.gov/Laws/Statutes/2025/627.70131"),("Fla. Stat. 627.70132","https://www.flsenate.gov/Laws/Statutes/2025/627.70132"),("Fla. Stat. 624.155","https://www.flsenate.gov/Laws/Statutes/2025/624.155"),("Fla. Stat. 626.854","https://flsenate.gov/Laws/Statutes/2025/626.854")],
),
"texas": dict(
 name="Texas", abbr="TX",
 title="Texas Insurance Claim Help: 15-Day Rules, 18% Interest, 61-Day Notice",
 desc="Free Texas insurance claim help: Prompt Payment deadlines in Insurance Code ch. 542, interest for late payment, the 61-day pre-suit notice for storm claims, and the 10% public adjuster cap.",
 h1="Insurance claim help in Texas",
 lead="Texas has a strong prompt-payment law and a separate unfair-practices law, but storm and hail claims carry an extra notice step that can cost you attorney's fees if you skip it.",
 short="A Texas insurer must <strong>acknowledge, start investigating and request what it needs within 15 days</strong> of notice, then <strong>accept or reject within 15 business days</strong> after it has everything (Tex. Ins. Code 542.055–.056). Late payment carries interest and attorney's fees under 542.060. For hail, wind and other weather claims you must send a <strong>pre-suit notice at least 61 days before suing</strong> (ch. 542A).",
 agency="Texas Department of Insurance", phone="(800) 252-3439",
 complaint_url="https://www.tdi.texas.gov/consumer/get-help-with-an-insurance-complaint.html",
 deadlines=[
  ("Acknowledge, investigate, request items","Within 15 days after notice of the claim.","Tex. Ins. Code 542.055"),
  ("Accept or reject in writing","Within 15 business days after receiving everything it requested. If it needs more time it must say why, and decide within 45 days after that notice.","Tex. Ins. Code 542.056"),
  ("Pay","Within 5 business days after notifying you it will pay.","Tex. Ins. Code 542.057"),
  ("Delay penalty trigger","Delaying payment more than 60 days after receiving all requested items (unless another period applies).","Tex. Ins. Code 542.058"),
  ("Your pre-suit notice (weather claims)","At least 61 days before filing suit, stating the specific complaint and the amount owed.","Tex. Ins. Code 542A.003"),
 ],
 badfaith="""<p>Texas policyholders usually rely on two statutes. <strong>Chapter 542</strong> (Prompt Payment of Claims) adds interest and attorney's fees when the insurer misses its deadlines: 18% a year for most claims, and for property claims covered by Chapter 542A a lower rate tied to the judgment rate plus five points. <strong>Chapter 541</strong> covers unfair or deceptive claim practices, such as misrepresenting the policy or failing to attempt a prompt, fair settlement once liability is reasonably clear; claims under it generally must be brought within <strong>two years</strong>.</p>""",
 suit="""<p>A breach-of-contract suit against a Texas insurer generally has a four-year statute of limitations, but a policy may shorten it: Texas law does not let a contract set a limitation period <strong>shorter than two years</strong>, and many homeowners policies use "two years and one day" from when the claim accrues. Chapter 541 claims run on their own two-year clock. The 61-day pre-suit notice for weather claims comes out of that time, so start early.</p>""",
 pa="""<p>Texas public adjusters must be licensed by TDI. Their total commission, however it is calculated, <strong>may not exceed 10% of the insurance settlement</strong> on the claim, including their expenses (Tex. Ins. Code 4102.104; 28 TAC 19.708). Contracts must carry a TDI notice in English and Spanish.</p>""",
 extra=[("Does the 61-day notice apply to every Texas claim?","No. Chapter 542A applies to first-party property claims arising from forces of nature, such as hail, wind, storms and floods. It does not apply to suits against the Texas Windstorm Insurance Association, which has its own procedures.")],
 related=[("/research/texas-claim-delay.html","Texas claim delay","The 60-day trigger and the interest that follows"),("/research/appraisal.html","Appraisal and umpire","Resolving a dispute over the amount"),("/research/wind-vs-flood.html","Wind vs. flood","Who pays when both hit")],
 sources=[("Tex. Ins. Code ch. 542","https://statutes.capitol.texas.gov/Docs/IN/htm/IN.542.htm"),("Tex. Ins. Code ch. 542A","https://statutes.capitol.texas.gov/Docs/IN/htm/IN.542A.htm"),("Tex. Ins. Code ch. 541","https://statutes.capitol.texas.gov/Docs/IN/htm/IN.541.htm"),("TDI bulletin on public adjusters","https://www.tdi.texas.gov/bulletins/2008/cc46.html")],
),
"georgia": dict(
 name="Georgia", abbr="GA",
 title="Georgia Insurance Claim Help: 60-Day Demand, Deadlines, Complaints",
 desc="Free Georgia insurance claim help: claim deadlines, the 60-day bad-faith demand under O.C.G.A. 33-4-6, the one- or two-year suit clause, public adjuster contract rules and where to complain.",
 h1="Insurance claim help in Georgia",
 lead="In Georgia, the single most important step in a stalled or underpaid property claim is a written demand. Without it, the bad-faith penalty is off the table no matter how badly the claim was handled.",
 short="Georgia insurers must <strong>acknowledge a claim within 15 days</strong> and generally decide within 60 days of notice. If a covered loss is not paid within <strong>60 days after your written demand</strong> and the refusal is in bad faith, the insurer owes up to <strong>50% of the loss or $5,000</strong>, whichever is greater, plus attorney's fees (O.C.G.A. 33-4-6). Many Georgia policies require suit within <strong>one or two years</strong> of the loss.",
 agency="Georgia Office of Commissioner of Insurance and Safety Fire", phone="(800) 656-2298",
 complaint_url="https://oci.georgia.gov/file-consumer-insurance-complaint",
 deadlines=[
  ("Acknowledge and send proof-of-loss forms","Within 15 days of notice of a first-party claim, unless it pays within that time.","Ga. Comp. R. & Regs. 120-2-52-.03"),
  ("Affirm or deny liability","Within 15 days of receiving a completed proof of loss, or 30 days after the claim is reported if none is required.","Ga. Comp. R. & Regs. 120-2-52-.03"),
  ("Outer limit with notice","If it needs more time it must tell you why, and the total may not exceed 60 days from notice of the claim unless it is still waiting on information it requested.","Ga. Comp. R. & Regs. 120-2-52-.03"),
  ("Pay","Within 10 days after coverage is confirmed and the amount is determined and not in dispute.","Ga. Comp. R. & Regs. 120-2-52-.03"),
  ("Bad-faith demand window","60 days from the insurer's receipt of your written demand.","O.C.G.A. 33-4-6"),
 ],
 badfaith="""<p>Georgia's bad-faith remedy for property claims is <strong>O.C.G.A. 33-4-6</strong>, and it is procedural before it is anything else. You must make a <strong>written demand</strong> for payment; the insurer then has <strong>60 days</strong>. If it does not pay and a jury finds the refusal was in bad faith, the insurer owes the loss plus a penalty of up to 50% of its liability or $5,000, whichever is greater, plus reasonable attorney's fees. Paying after day 60 does not erase the claim. Within 20 days of filing suit, a copy of the demand and complaint must be mailed to the Insurance Commissioner.</p>""",
 suit="""<p>Georgia's general contract limitation period is six years, but property policies commonly shorten it. Georgia's standard fire policy has required a <strong>two-year</strong> minimum for fire coverage on policies issued after June 2006, yet Georgia courts have also enforced <strong>one-year</strong> "Suit Against Us" clauses on other coverages. The 60-day demand does not pause the suit deadline. Find the clause in your policy and count from the date of loss.</p>""",
 pa="""<p>Georgia public adjusters must be licensed by the Commissioner and use a written, approved contract that states the fee and displays <strong>"WE REPRESENT THE INSURED ONLY."</strong> The contract may not let the adjuster take the entire fee out of the first check instead of a percentage of each check, or require the insurer to pay the adjuster alone (O.C.G.A. 33-23-43.2).</p>""",
 extra=[("Does a Georgia demand letter need special wording?","The statute requires a demand by the policyholder for payment of a covered loss. State the amount, how you calculated it, the policy basis, and keep proof of delivery, because the 60 days run from receipt.")],
 related=[("/research/georgia-60-day-demand.html","Georgia 60-day demand","How the bad-faith penalty is triggered"),("/research/sworn-proof-of-loss.html","Sworn proof of loss","Starting the 15-day decision clock"),("/research/underpaid-claim.html","Underpaid claim","Building the number you demand")],
 sources=[("O.C.G.A. 33-4-6","https://codes.findlaw.com/ga/title-33-insurance/ga-code-sect-33-4-6/"),("Ga. Comp. R. & Regs. 120-2-52-.03","https://www.law.cornell.edu/regulations/georgia/Ga-Comp-R-Regs-R-120-2-52-.03"),("O.C.G.A. 33-23-43.2","https://codes.findlaw.com/ga/title-33-insurance/ga-code-sect-33-23-43-2/"),("O.C.G.A. 33-32-1 (standard fire policy)","https://law.justia.com/codes/georgia/2020/title-33/chapter-32/section-33-32-1/")],
),
"louisiana": dict(
 name="Louisiana", abbr="LA",
 title="Louisiana Insurance Claim Help: 14/30-Day Rules, Penalties, Appraisal",
 desc="Free Louisiana insurance claim help: the 14- and 30-day deadlines in La. R.S. 22:1892, the 50% penalty, the 24-month suit minimum, the statutory appraisal clock and where to complain.",
 h1="Insurance claim help in Louisiana",
 lead="Louisiana writes more of the claim process into statute than most states. Deadlines, penalties and even the appraisal clause are set by law, which gives policyholders specific dates to hold the insurer to.",
 short="A Louisiana insurer must <strong>begin adjusting within 14 days</strong> of notice (30 days after a catastrophic loss) and <strong>pay within 30 days</strong> of satisfactory proof of loss. Arbitrary or capricious failure to pay can bring a <strong>50% penalty</strong> on the amount found due, or $1,000 if greater (La. R.S. 22:1892). A policy cannot cut the time to sue on a first-party claim to <strong>less than 24 months</strong> from the loss (La. R.S. 22:868).",
 agency="Louisiana Department of Insurance", phone="(800) 259-5300",
 complaint_url="https://www.ldi.la.gov/onlineservices/ConsumerComplaintForm",
 deadlines=[
  ("Begin loss adjustment","Within 14 days after notice of loss, or 30 days for a catastrophic loss; the commissioner can add up to 30 more days after a declared emergency or disaster.","La. R.S. 22:1892"),
  ("Pay the amount due","Within 30 days after receiving satisfactory proof of loss.","La. R.S. 22:1892"),
  ("Written settlement offer","Within the period the statute sets after satisfactory proof of loss.","La. R.S. 22:1892"),
  ("Appraisal: name your appraiser","Within 20 days of a written appraisal demand; umpire within 15 days; appraisers have 30 days (60 by agreement).","La. R.S. 22:1892(G)"),
  ("Your suit deadline floor","Policy may not shorten first-party suits to less than 24 months from the inception of the loss.","La. R.S. 22:868(B)"),
 ],
 badfaith="""<p>Louisiana's claim-payment and good-faith rules now sit together in <strong>La. R.S. 22:1892</strong>. If the insurer fails to pay within 30 days of satisfactory proof of loss and that failure is found <strong>arbitrary, capricious or without probable cause</strong>, it owes a penalty of <strong>50% of the amount found due</strong> (plus proven economic damages), or $1,000 if greater, along with attorney's fees and costs.</p>
<p>The same section states the insurer's <strong>duty of good faith and fair dealing</strong> and makes it liable for proven economic damages when it breaches that duty. For claims involving a home or other immovable property, the statute routes penalties through its own subsection and R.S. 22:1892.2, which have been amended recently. Older guides that cite a separate R.S. 22:1973 penalty may be out of date; check the current text.</p>""",
 suit="""<p>Louisiana calls the time limit to sue "prescription." Many Louisiana property policies use the <strong>24-month</strong> minimum the statute allows, counted from the date of loss. The Louisiana Supreme Court held in 2026 that an <strong>unconditional payment</strong> on a first-party property claim interrupts prescription, but do not plan around that: calendar 24 months from the loss and file before it if the claim is unresolved. A 2026 amendment to R.S. 22:868(B) adds a written-notice requirement effective January 1, 2027; check the current text.</p>""",
 pa="""<p>Louisiana public adjusters must be licensed by the Louisiana Department of Insurance, and state law regulates what their contracts may charge and contain. Verify the license on LDI's website and get the fee in writing before signing.</p>""",
 extra=[("Does Louisiana have a hurricane mediation program?","Yes. After a declared named-storm emergency, Louisiana's program allows an insured to request mediation of a residential property claim within the program's dollar limits. Ask LDI at the number above whether your claim qualifies.")],
 related=[("/research/louisiana-appraisal.html","Louisiana appraisal clock","The 20/15/30-day clause the policy must contain"),("/research/louisiana-overhead-and-profit.html","Louisiana overhead and profit","When contractor O&amp;P is owed"),("/research/hurricane-named-storm-deductible.html","Hurricane deductible","How a percentage deductible is applied")],
 sources=[("La. R.S. 22:1892 (2025)","https://law.justia.com/codes/louisiana/revised-statutes/title-22/rs-22-1892/"),("La. R.S. 22:868","https://legis.la.gov/Legis/Law.aspx?d=507749")],
),
}

CSS = open(os.path.join(os.path.dirname(__file__), "style.css")).read() if os.path.exists(os.path.join(os.path.dirname(__file__), "style.css")) else ""

IMAGES = {
 "ohio": ("/images/editorial/states/ohio-claim-help.webp", 880, 544,
          "Illustration of the Ohio Statehouse in Columbus beside the Ohio state flag",
          "Ohio insurance complaints go to the Ohio Department of Insurance in Columbus. Illustration."),
 "florida": ("/images/editorial/states/florida-claim-help.webp", 1246, 544,
          "Illustration of the Florida Capitol in Tallahassee beside the Florida state flag",
          "Florida insurance complaints go to the Department of Financial Services in Tallahassee. Illustration."),
 "texas": ("/images/editorial/states/texas-claim-help.webp", 1357, 544,
          "Illustration of the Texas Capitol in Austin beside the Texas state flag",
          "Texas insurance complaints go to the Texas Department of Insurance in Austin. Illustration."),
 "georgia": ("/images/editorial/states/georgia-claim-help.webp", 1040, 544,
          "Illustration of the Georgia State Capitol in Atlanta beside the Georgia state flag",
          "Georgia insurance complaints go to the Office of Commissioner of Insurance in Atlanta. Illustration."),
}

def figure(slug):
    if slug not in IMAGES: return ""
    src,w,h,alt,cap = IMAGES[slug]
    return f'<figure style="margin:24px 0"><img src="{src}" alt="{E(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async" style="width:100%;height:auto;border-radius:10px"><figcaption style="font-size:13px;color:var(--dim);margin-top:6px">{E(cap)}</figcaption></figure>'

def page(slug, s):
    url = f"{BASE}/research/insurance-claim-help-{slug}.html"
    n = s["name"]
    faqs = [
      (f"Where do I file an insurance complaint in {n}?", f"With the {s['agency']}. Filing is free and you do not need a lawyer. The consumer line is {s['phone']}."),
      (f"Can I get free help with an insurance claim in {n}?", f"Yes. The {s['agency']} helps with complaints at no cost, legal aid organizations in {n} take some insurance cases, and our free guides and PAi Claims software help you organize the claim yourself."),
    ] + s["extra"]
    ld = {"@context":"https://schema.org","@graph":[
      {"@type":"Article","@id":url+"#article","headline":s["h1"],"description":s["desc"],"url":url,
       "datePublished":TODAY,"dateModified":TODAY,"inLanguage":"en-US",
       "author":{"@id":BASE+"/#organization"},"publisher":{"@id":BASE+"/#organization"},
       "about":{"@type":"Thing","name":f"Insurance claims in {n}"},"spatialCoverage":{"@type":"State","name":n}},
      {"@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Home","item":BASE+"/"},
        {"@type":"ListItem","position":2,"name":"Research","item":BASE+"/research/"},
        {"@type":"ListItem","position":3,"name":s["h1"]}]},
      {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}]}
    rows = "\n".join(f"<tr><td><strong>{E(a)}</strong></td><td>{E(b)}</td><td class=\"cite\">{E(c)}</td></tr>" for a,b,c in s["deadlines"])
    rel = "\n".join(f'<a href="{h}"><strong>{t}</strong><span>{d}</span></a>' for h,t,d in s["related"])
    srcs = "\n".join(f'<li><a href="{u}" rel="nofollow noopener" target="_blank">{E(t)}</a></li>' for t,u in s["sources"])
    faqhtml = "\n".join(f"<h3>{E(q)}</h3>\n<p>{E(a)}</p>" for q,a in faqs)
    return f"""<!doctype html><html lang="en"><head>
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18465563654"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','AW-18465563654');gtag('config','G-WHE8ZTJQG8');</script>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(s['title'])}</title>
<meta name="description" content="{E(s['desc'])}">
<link rel="canonical" href="{url}"><meta name="theme-color" content="#08111F">
<meta property="og:title" content="{E(s['title'])}">
<meta property="og:description" content="{E(s['desc'])}">
<meta property="og:url" content="{url}"><meta property="og:type" content="article">
<meta property="og:site_name" content="yPrivateAI &middot; NFCcop"><meta property="og:image" content="{BASE + IMAGES[slug][0] if slug in IMAGES else BASE + '/og-pai.png'}">
<meta name="twitter:card" content="summary_large_image">
<style>
:root{{--bg:#08111F;--card:#0E1B2E;--line:#1E3350;--ink:#E8EFF7;--dim:#9DB2CC;--accent:#4DA3FF}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.7 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}}
a{{color:var(--accent);text-decoration:none}}a:hover{{text-decoration:underline}}
.wrap{{max-width:780px;margin:0 auto;padding:0 20px}}
header{{border-bottom:1px solid var(--line);padding:14px 0;font-size:14px}}header .wrap{{display:flex;gap:18px;flex-wrap:wrap;align-items:center}}header .brand{{font-weight:700;color:var(--ink)}}
h1{{font-size:31px;line-height:1.25;margin:32px 0 16px}}h2{{font-size:21px;margin:38px 0 12px;border-bottom:1px solid var(--line);padding-bottom:6px}}h3{{font-size:17px;margin:22px 0 6px}}
p{{margin:0 0 15px}}.crumbs{{font-size:13px;color:var(--dim);margin-top:18px}}
.note{{background:var(--card);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:8px;padding:14px 16px;margin:24px 0;font-size:15px;color:var(--ink)}}
.note.small{{font-size:13px;color:var(--dim)}}
table{{width:100%;border-collapse:collapse;margin:14px 0;font-size:14px}}td,th{{border:1px solid var(--line);padding:9px 10px;vertical-align:top;text-align:left}}th{{background:var(--card)}}td.cite{{color:var(--dim);white-space:nowrap;font-size:12.5px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;margin:16px 0}}
.grid a{{display:block;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}}.grid a strong{{display:block;color:var(--ink);margin-bottom:4px}}.grid a span{{font-size:13px;color:var(--dim)}}
.cta{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:22px;margin:38px 0;text-align:center}}
.btn{{display:inline-block;background:var(--accent);color:#04121F;font-weight:700;border-radius:8px;padding:11px 20px;margin-top:12px}}
footer{{border-top:1px solid var(--line);margin-top:48px;padding:22px 0 44px;font-size:13px;color:var(--dim)}}
@media(max-width:600px){{td.cite{{white-space:normal}}}}
</style>
<script defer src="/button-conversions.js"></script>
<script type="application/ld+json">
{json.dumps(ld, indent=1)}
</script>
</head><body>
<header><div class="wrap">
<a class="brand" href="{BASE}/">PAi</a>
<a href="{BASE}/pai-claims.html">PAi Claims</a>
<a href="{BASE}/pai-legal.html">PAi Legal</a>
<a href="./index.html">Research</a>
<a href="{BASE}/donate.html">Donate</a>
</div></header><main class="wrap">
<div class="crumbs"><a href="/">Home</a> &rsaquo; <a href="./index.html">Research</a> &rsaquo; <a href="./insurance-complaint-by-state.html">By state</a> &rsaquo; {n}</div>
<h1>{s['h1']}</h1>
<p>{s['lead']}</p>
<div class="note"><strong>The short answer.</strong> {s['short']}</div>
{figure(slug)}

<h2>Claim deadlines your insurer must meet in {n}</h2>
<p>These are the main clocks. Each one starts from a specific event, so write down the date you gave notice, the date you sent proof of loss, and the date of every reply.</p>
<table><thead><tr><th>Step</th><th>Deadline</th><th>Source</th></tr></thead><tbody>
{rows}
</tbody></table>
<p>Keep a dated log of every call, email and letter. See <a href="./claim-communication-log.html">keeping a claim communication log</a> and <a href="./insurer-payment-deadlines-by-state.html">insurer payment deadlines by state</a>.</p>

<h2>Bad faith in {n}</h2>
{s['badfaith']}

<h2>How long you have to sue in {n}</h2>
{s['suit']}
<p>More on this: <a href="./lawsuit-deadline.html">insurance lawsuit deadlines</a>.</p>

<h2>Disputing the amount: appraisal</h2>
<p>If the insurer agrees the loss is covered but you disagree on the dollar amount, most {n} property policies let either side demand <strong>appraisal</strong>: each side picks an appraiser, the two pick an umpire, and an award signed by two of the three sets the amount. Appraisal settles value, not coverage. Read <a href="./appraisal.html">how appraisal works</a> before you invoke it, because it can affect other deadlines.</p>

<h2>Public adjusters in {n}</h2>
{s['pa']}
<p>Compare: <a href="./public-adjuster-vs-attorney.html">public adjuster vs. attorney</a>.</p>

<h2>Where to complain in {n}</h2>
<p>Insurance complaints in {n} go to the <strong>{s['agency']}</strong>. Filing is free, you do not need a lawyer, and the insurer must answer the regulator in writing. Consumer line: <strong>{s['phone']}</strong>.</p>
<p><a href="{s['complaint_url']}" rel="noopener" target="_blank">Official complaint page</a> &middot; <a href="./file-insurance-complaint-{slug}.html">Our step-by-step guide to filing a complaint in {n}</a></p>

<h2>Free help in {n}</h2>
<div class="grid">
<a href="/legal-help/free-legal-aid-{slug}.html"><strong>Free legal aid in {n}</strong><span>Nonprofit lawyers who take some insurance cases</span></a>
<a href="/legal-help/small-claims-court-{slug}.html"><strong>Small claims court in {n}</strong><span>For smaller disputed amounts</span></a>
<a href="/states/{slug}.html"><strong>{n} state guide</strong><span>Benefits, disaster aid and other help</span></a>
<a href="/denied-insurance-claim.html"><strong>Denied insurance claim</strong><span>First steps after a denial</span></a>
</div>

<h2>Common questions</h2>
{faqhtml}

<h2>Related guides</h2>
<div class="grid">
{rel}
<a href="./request-claim-file-and-policy.html"><strong>Request your claim file</strong><span>Get the policy and the insurer's notes</span></a>
</div>

<div class="cta"><strong>Organize your {n} claim for free</strong>
<p>PAi Claims is Windows software from our nonprofit. It keeps your photos, letters, policy and estimates in one claim record, builds a line-item repair estimate, and helps you draft claim letters. Your files stay on your computer.</p>
<a class="btn" href="https://apps.microsoft.com/detail/9P255VXPD5B4">Get PAi Claims</a></div>

<h2>Sources</h2>
<ul>
{srcs}
</ul>
<div class="note small">This page summarizes {n} law as read on {TODAY}. It is general information, not legal advice, and NFCcop is not a law firm. Laws and policy wording change; check the current text and your own policy, and talk to a licensed {n} attorney about deadlines in your case.</div>
</main><footer><div class="wrap">
<p><strong>The New Faith Church and Co-op, Inc. (NFCcop)</strong>, a 501(c)(3) nonprofit &middot; Ray City, Georgia &middot; <a href="mailto:support@yprivateai.com">support@yprivateai.com</a></p>
<p><a href="{BASE}/">Home</a> &middot; <a href="{BASE}/privacy.html">Privacy</a> &middot; <a href="./index.html">All research topics</a> &middot; <a href="{BASE}/donate.html">Donate</a></p>
</div></footer></body></html>
"""

def main(root):
    out = []
    for slug, s in STATES.items():
        p = os.path.join(root, "research", f"insurance-claim-help-{slug}.html")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(page(slug, s))
        out.append(slug)
    # sitemap
    sm = os.path.join(root, "sitemap.xml")
    x = open(sm, encoding="utf-8").read()
    add = ""
    for slug in out:
        u = f"{BASE}/research/insurance-claim-help-{slug}.html"
        if u not in x:
            add += f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n"
    if add:
        x = x.replace("</urlset>", add + "</urlset>")
        open(sm, "w", encoding="utf-8", newline="\n").write(x)
    # link from each state's complaint page (once)
    for slug in out:
        p = os.path.join(root, "research", f"file-insurance-complaint-{slug}.html")
        if not os.path.exists(p): continue
        h = open(p, encoding="utf-8").read()
        mark = f"insurance-claim-help-{slug}.html"
        if mark in h: continue
        n = STATES[slug]["name"]
        box = f'<div class="nfc-hub" style="margin:22px 0;padding:14px 16px;background:#eff6ff;border:1px solid #bfdbfe;border-left:5px solid #1e3a8a;border-radius:8px"><strong>Full {n} claim guide:</strong> deadlines your insurer must meet, bad-faith rules, suit deadlines and public adjuster rules. <a href="./{mark}">Insurance claim help in {n} &rarr;</a></div>\n'
        h2 = re.sub(r"(\n<h2>)", "\n" + box.rstrip("\n") + r"\1", h, count=1)
        open(p, "w", encoding="utf-8", newline="\n").write(h2)
    # research index card
    ri = os.path.join(root, "research", "index.html")
    h = open(ri, encoding="utf-8").read()
    cards = "".join(f'<a href="./insurance-claim-help-{s}.html"><strong>Insurance Claim Help: {STATES[s]["name"]}</strong><span>Deadlines, bad faith, suit limits and complaints in {STATES[s]["name"]}</span></a>' for s in out if f"insurance-claim-help-{s}.html" not in h)
    if cards:
        h = h.replace('<h2>Topics</h2><div class="grid">', '<h2>Topics</h2><div class="grid">' + cards, 1)
        open(ri, "w", encoding="utf-8", newline="\n").write(h)
    print("built:", out)

if __name__ == "__main__":
    main(sys.argv[1])
