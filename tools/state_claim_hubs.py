"""Build /research/insurance-claim-help-<state>.html hub pages for yprivateai.com.
Usage: python state_claim_hubs.py <repo_root>
"""
import html, json, sys, os, re
from datetime import date

TODAY = "2026-12-01"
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
"north-carolina": dict(
 name="North Carolina", abbr="NC", published="2026-12-01",
 title="North Carolina Insurance Claim Help: Deadlines, Bad Faith, Complaints",
 desc="Free North Carolina insurance claim help: the 30-day acknowledgment rule, unfair claim practices and treble damages, the 3-year suit deadline, public adjuster rules and where to complain.",
 h1="Insurance claim help in North Carolina",
 lead="North Carolina gives policyholders two strong tools: a suit deadline that a policy cannot shorten, and an unfair-practices law that can triple damages when an insurer mishandles a claim.",
 short="A North Carolina insurer must <strong>acknowledge a claim within 30 days</strong> of written or electronic notice (G.S. 58-3-100(c)) and mail payment <strong>within 10 business days</strong> after a claim is settled (11 NCAC 04 .0421). Unfair claim practices listed in G.S. 58-63-15(11) can support a claim under the state's unfair and deceptive trade practices law, with <strong>treble damages and attorney's fees</strong>. You generally have <strong>3 years from the date of loss</strong> to sue, and the policy cannot shorten that.",
 agency="North Carolina Department of Insurance", phone="(855) 408-1212",
 complaint_url="https://www.ncdoi.gov/contactscomplaints/assistance-or-file-complaint",
 deadlines=[
  ("Acknowledge your claim","Within 30 days after receiving written or electronic notice of the claim.","G.S. 58-3-100(c)"),
  ("Answer your communications","Reasonably promptly. Failing to acknowledge and act reasonably promptly on claim communications is an unfair claim practice.","G.S. 58-63-15(11)"),
  ("Affirm or deny coverage","Within a reasonable time after proof-of-loss statements are completed. North Carolina sets no fixed day count for this step.","G.S. 58-63-15(11)"),
  ("Pay a settled claim","Mailed or delivered within 10 business days after the claim is settled.","11 NCAC 04 .0421"),
  ("Your suit deadline","3 years from the date of loss. A policy may not set a shorter period.","G.S. 58-44-16; 1-52(12)"),
 ],
 badfaith="""<p>North Carolina policyholders usually rely on two routes. The first is the <strong>unfair and deceptive trade practices</strong> statute, G.S. 75-1.1. The claim-handling misconduct listed in <strong>G.S. 58-63-15(11)</strong>, such as not attempting in good faith to settle a claim once liability is reasonably clear, does not create a lawsuit on its own, but the North Carolina Supreme Court held in <em>Gray v. North Carolina Insurance Underwriting Ass'n</em> (2000) that it can establish a violation of 75-1.1. That opens the door to <strong>treble damages and attorney's fees</strong>.</p>
<p>The second is the common-law <strong>bad-faith tort</strong>, which can support punitive damages. Courts require a refusal to pay after the insurer recognized a valid claim, bad faith, and aggravating or outrageous conduct. You can plead both, but you cannot collect both punitive and treble damages for the same conduct.</p>""",
 suit="""<p>North Carolina's standard fire policy statute requires at least <strong>three years</strong> to sue, and G.S. 1-52(12) sets a three-year limitation for claims under those policies. Courts have applied it to non-fire property losses too, and a policy clause giving you less time is void. Watch the start date: federal courts applying North Carolina law have held the three years run from the <strong>date of loss</strong>, not from the date the insurer denied or underpaid. A slow claim can eat most of that time.</p>""",
 pa="""<p>North Carolina public adjusters must be licensed under Article 33A of Chapter 58. The contract must be in writing and state the <strong>exact percentage</strong> if the fee is a share of the settlement, and the adjuster may not take any fee or deposit <strong>before the claim is settled</strong> (G.S. 58-33A-60, -65). For a <strong>catastrophic incident</strong>, the Department of Insurance says the fee may not exceed <strong>10%</strong> of the settlement.</p>""",
 extra=[("Does North Carolina's 3-year suit deadline start when my claim is denied?","Courts applying North Carolina law have held it runs from the date of loss, not the date of denial. Count three years from the day the damage happened and do not wait for the insurer to finish.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/appraisal.html","Appraisal and umpire","Resolving a dispute over the amount"),("/research/underpaid-claim.html","Underpaid claim","Building the number you ask for")],
 sources=[("G.S. 58-3-100","https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_58/GS_58-3-100.html"),("G.S. 58-63-15","https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_58/GS_58-63-15.html"),("11 NCAC 04 .0421","https://regulations.justia.com/states/north-carolina/title-11/chapter-04/section-0400/section-04-0421"),("G.S. 1-52","https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_1/GS_1-52.html"),("G.S. 58-33A-60 (public adjuster fees)","https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_58/GS_58-33A-60.html"),("Gray v. N.C. Ins. Underwriting Ass'n (2000)","https://cite.case.law/nc/352/61/")],
),
"south-carolina": dict(
 name="South Carolina", abbr="SC", published="2026-12-01",
 title="South Carolina Insurance Claim Help: 90-Day Demand, Bad Faith, Complaints",
 desc="Free South Carolina insurance claim help: the 20-day proof-of-loss form rule, attorney's fees after a 90-day demand, the bad-faith tort, the 3-year suit rule and public adjuster limits.",
 h1="Insurance claim help in South Carolina",
 lead="South Carolina sets fewer day-by-day claim deadlines than some states, but it protects policyholders in two other ways: a written demand that can shift attorney's fees to the insurer, and a ban on policy clauses that cut the time to sue.",
 short="A South Carolina insurer must send <strong>proof-of-loss forms within 20 days</strong> of notice (S.C. Code 38-59-10). If it refuses to pay a covered claim <strong>within 90 days after your demand</strong> and the refusal was without reasonable cause or in bad faith, the court adds <strong>attorney's fees</strong>, up to one-third of the judgment (38-59-40). South Carolina recognizes a <strong>bad-faith tort</strong> (<em>Nichols v. State Farm</em>, 1983), and a policy <strong>cannot shorten</strong> the three-year time to sue (15-3-140).",
 agency="South Carolina Department of Insurance", phone="(800) 768-3467",
 complaint_url="https://doi.sc.gov/8/Consumers",
 deadlines=[
  ("Send proof-of-loss forms","Within 20 days after notice of loss. If it does not, you are treated as complying with the policy's proof-of-loss requirement once you submit written proof within the policy's time.","S.C. Code 38-59-10"),
  ("Acknowledge your communications","With reasonable promptness. South Carolina's improper-claim-practices list sets no fixed day count.","S.C. Code 38-59-20"),
  ("Pay after your written demand","90 days after the demand. A refusal without reasonable cause or in bad faith makes the insurer pay your reasonable attorney's fees.","S.C. Code 38-59-40"),
  ("Your suit deadline","3 years for contract claims. A policy clause setting a shorter time does not bar the suit.","S.C. Code 15-3-530; 15-3-140"),
 ],
 badfaith="""<p>South Carolina recognizes a <strong>tort</strong> for an insurer's bad-faith refusal to pay first-party benefits. In <em>Nichols v. State Farm</em> (1983), the state Supreme Court held that an insured who shows <strong>bad faith or unreasonable action</strong> in processing a claim can recover consequential damages, and punitive damages when the conduct was willful or in reckless disregard of the insured's rights. The flip side: if the insurer had a <strong>reasonable ground for contesting</strong> the claim, it is not bad faith.</p>
<p>Separately, <strong>S.C. Code 38-59-40</strong> shifts attorney's fees to the insurer when it refuses to pay a covered claim within 90 days after the policyholder's demand without reasonable cause or in bad faith. The improper-claim-practices list in 38-59-20 is enforced by the Department of Insurance; a federal court has predicted it does not give policyholders a separate right to sue.</p>""",
 suit="""<p>South Carolina's statute of limitations for contract claims is <strong>three years</strong> (S.C. Code 15-3-530), and <strong>S.C. Code 15-3-140</strong> says no contract clause can bar a suit brought within the statutory period. South Carolina courts have applied that to insurance policies, so a "suit within one year" clause does not cut your time short. When the three years start can be disputed, so do not wait on a slow claim; ask a South Carolina attorney early.</p>""",
 pa="""<p>South Carolina public adjusters must be licensed under Chapter 92 of Title 38. Their fee may not exceed <strong>10% of the insurance settlement</strong>, they may not take a fee or deposit <strong>before settlement</strong>, and you can <strong>rescind the contract within five business days</strong> after signing (S.C. Code 38-92-120, -130).</p>""",
 extra=[("How does the South Carolina 90-day demand work?","Send the insurer a written demand for payment of the covered loss and keep proof of the date. If it refuses to pay within 90 days and a court later finds the refusal was without reasonable cause or in bad faith, the insurer pays your reasonable attorney's fees, capped at one-third of the judgment.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/appraisal.html","Appraisal and umpire","Resolving a dispute over the amount"),("/research/underpaid-claim.html","Underpaid claim","Building the number you demand")],
 sources=[("S.C. Code Title 38, Chapter 59 (claims practices)","https://www.scstatehouse.gov/code/statmast?chapter=59&title=38"),("S.C. Code 38-59-40","https://law.justia.com/codes/south-carolina/title-38/chapter-59/section-38-59-40/"),("S.C. Code 15-3-140","https://law.justia.com/codes/south-carolina/2019/title-15/chapter-3/section-15-3-140/"),("S.C. Code Title 38, Chapter 92 (public adjusters)","https://www.scstatehouse.gov/code/t38c092.php"),("Nichols v. State Farm (1983)","https://case-law.vlex.com/vid/nichols-v-state-farm-894549963")],
),
"alabama": dict(
 name="Alabama", abbr="AL", published="2026-12-01",
 title="Alabama Insurance Claim Help: 15/30-Day Rules, Bad Faith, Suit Deadlines",
 desc="Free Alabama insurance claim help: the 15- and 30-day claim rules in Ala. Admin. Code 482-1-125, normal and abnormal bad faith, the 6-year contract deadline, and why public adjusters are not licensed.",
 h1="Insurance claim help in Alabama",
 lead="Alabama handles claims differently from most states. Its deadlines are set by Department of Insurance regulation, its bad-faith law is strict, policies cannot cut your time to sue, and public adjusters are not licensed at all.",
 short="Alabama insurers must <strong>acknowledge a claim within 15 days</strong> and <strong>accept or deny within 30 days</strong> of receiving proof of loss, with written reasons if they need more time (Ala. Admin. Code 482-1-125). A policy <strong>cannot shorten</strong> the six-year contract deadline (Ala. Code 6-2-15), but a bad-faith claim has only <strong>two years</strong>. Alabama does <strong>not license public adjusters</strong>, and the State Bar treats negotiating a claim for an insured as the practice of law.",
 agency="Alabama Department of Insurance", phone="(334) 241-4141",
 complaint_url="https://aldoi.gov/consumers/filecomplaint.aspx",
 deadlines=[
  ("Acknowledge your claim","Within 15 days of notice, unless it pays within that time.","Ala. Admin. Code 482-1-125-.06(1)"),
  ("Send claim forms and instructions","Within 15 days of notice.","Ala. Admin. Code 482-1-125-.06(4)"),
  ("Answer your letters","Within 15 days when your written communication asks for a response.","Ala. Admin. Code 482-1-125-.06(3)"),
  ("Accept or deny","Within 30 days after receiving proof of loss; a denial must be in writing. If it needs more time it must say why within those 30 days, and again every 45 days.","Ala. Admin. Code 482-1-125-.07"),
  ("Your suit deadline","Breach of contract: 6 years, and a policy clause shortening it is void. Bad faith: 2 years.","Ala. Code 6-2-34; 6-2-15; 6-2-38"),
 ],
 badfaith="""<p>Alabama recognized the tort of bad-faith refusal to pay in 1981 (<em>Chavers v. National Security Fire &amp; Casualty</em>), and its courts describe two versions. In the <strong>"normal"</strong> case, you must show you would be entitled to a <strong>directed verdict on the contract claim</strong>: in other words, the insurer had no legitimate or arguable reason to refuse (<em>National Savings Life Ins. Co. v. Dutton</em>, 1982). In the <strong>"abnormal"</strong> case, you show the insurer <strong>intentionally failed to determine</strong> whether it had a legitimate or arguable reason, for example by not properly investigating.</p>
<p>That is a high bar. Alabama has not adopted the model Unfair Claims Settlement Practices Act; its handling standards come from the Department of Insurance regulation above, which matters most when you build the record of what the insurer did and did not investigate.</p>""",
 suit="""<p>A breach-of-contract suit on a written policy has <strong>six years</strong> (Ala. Code 6-2-34), and Ala. Code 6-2-15 makes any agreement for a shorter period void, so a "suit within two years" clause does not cut that time. The <strong>bad-faith tort</strong> is different: it carries a <strong>two-year</strong> limitation (Ala. Code 6-2-38), which can expire long before the contract claim. If you think the insurer acted in bad faith, talk to an Alabama attorney well inside two years.</p>""",
 pa="""<p>Alabama is one of the few states that <strong>does not license public adjusters</strong>. The Alabama State Bar takes the position that negotiating or adjusting a claim directly with the insurer on an insured's behalf is the practice of law, and a 2016 bill to license public adjusters did not pass. In Alabama, your options are to handle the claim yourself, hire an Alabama attorney, or get independent repair estimates to support your numbers. Be wary of anyone advertising as an "Alabama public adjuster."</p>""",
 extra=[("Can I hire a public adjuster in Alabama?","Public adjusters are not licensed in Alabama, and the State Bar treats negotiating a claim for an insured as the practice of law. An Alabama attorney can represent you, and a contractor's written estimate can support your claim amount.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/sworn-proof-of-loss.html","Sworn proof of loss","Starting Alabama's 30-day decision clock"),("/research/public-adjuster-vs-attorney.html","Public adjuster vs. attorney","Why Alabama is different")],
 sources=[("Ala. Admin. Code ch. 482-1-125","https://admincode.legislature.state.al.us/api/chapter/482-1-125"),("Ala. Code 6-2-15","https://law.justia.com/codes/alabama/2017/title-6/chapter-2/article-1/section-6-2-15/"),("National Savings Life Ins. Co. v. Dutton (1982)","https://case-law.vlex.com/vid/national-sav-life-ins-891406251"),("NIPR: Alabama public adjusters","https://nipr.com/node/1154")],
),
"mississippi": dict(
 name="Mississippi", abbr="MS", published="2026-12-01",
 title="Mississippi Insurance Claim Help: Bad Faith, 3-Year Suit Rule, Complaints",
 desc="Free Mississippi insurance claim help: why there are no state claim-handling deadlines, the bad-faith and punitive damages standard, the 3-year suit rule a policy cannot shorten, and the 10% public adjuster cap.",
 h1="Insurance claim help in Mississippi",
 lead="Mississippi has no general statute or regulation that sets day-by-day deadlines for property claims. That puts more weight on your policy, on a careful paper trail, and on two rules Mississippi does have: a protected suit deadline and a real bad-faith remedy.",
 short="Mississippi has <strong>no general claim-handling statute or regulation</strong> setting deadlines for property insurers, so the clocks come from your policy and the courts. A policy <strong>cannot shorten</strong> the <strong>three-year</strong> time to sue (Miss. Code 15-1-5, 15-1-49). Punitive damages for bad faith require that the insurer had <strong>no arguable basis</strong> for denying the claim and acted with malice or gross negligence. Public adjuster fees are capped at <strong>10%</strong>.",
 agency="Mississippi Insurance Department", phone="(800) 562-2957",
 complaint_url="https://www.mid.ms.gov/mississippi-insurance-department/consumers/file-a-complaint/",
 deadlines=[
  ("Acknowledge, decide, pay","No fixed number of days in Mississippi statute or regulation for property claims. Your policy's terms and the courts' reasonableness standard apply.","No state rule"),
  ("Your notice and proof of loss","Set by your policy's \"Duties after loss\" section. Read it now; missing a policy deadline can hurt the claim.","Your policy"),
  ("Your suit deadline","3 years after the claim accrues. Any policy clause that shortens it is void.","Miss. Code 15-1-49; 15-1-5"),
 ],
 badfaith="""<p>Mississippi treats bad-faith claim handling as an <strong>independent tort</strong>. To recover <strong>punitive damages</strong>, you must show the insurer (1) had <strong>no arguable or legitimate basis</strong>, in fact or law, for denying or delaying the claim, and (2) acted with <strong>malice or gross negligence</strong> in disregard of your rights. Coverage must be established first. If the insurer had an arguable reason, punitive damages are off the table.</p>
<p>Mississippi courts also allow some <strong>extra-contractual damages</strong>, such as consequential losses, on a lesser showing that the insurer lacked a reasonably arguable basis. Because Mississippi sets no handling deadlines by rule, a dated record of every request, response and delay is often the core evidence.</p>""",
 suit="""<p>Mississippi's general limitation period is <strong>three years</strong> (Miss. Code 15-1-49), and <strong>Miss. Code 15-1-5</strong> says limitation periods cannot be changed by contract; any clause that tries is void. So a policy's "suit within one year" clause does not bind you. When the three years start (the loss, a denial, or something else) can be argued, so count from the earliest date and file before it if the claim is unresolved.</p>""",
 pa="""<p>Mississippi public adjusters must be licensed by the Mississippi Insurance Department. Their compensation may not exceed <strong>10%</strong> of the settlement or claim proceeds (19 Miss. Admin. Code Pt. 1, R. 36.10), they may not take a fee <strong>before partial or full settlement</strong>, and a 2024 amendment limits fees on money the insurer had already offered or agreed before you signed with the adjuster (Miss. Code 83-17-523).</p>""",
 extra=[("Does Mississippi law set a deadline for my insurer to pay a home claim?","No general statute or regulation sets one for property claims. Ask the insurer in writing for a decision date, keep a dated log, and file a complaint with the Insurance Department if the claim stalls.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/appraisal.html","Appraisal and umpire","Resolving a dispute over the amount"),("/research/wind-vs-flood.html","Wind vs. flood","Who pays when both hit")],
 sources=[("Miss. Code 15-1-5","https://law.justia.com/codes/mississippi/2020/title-15/chapter-1/section-15-1-5/"),("Miss. Code 15-1-49","https://law.justia.com/codes/mississippi/2010/title-15/1/15-1-49"),("Miss. Code 83-17-523","https://law.justia.com/codes/mississippi/2020/title-83/chapter-17/article-11/section-83-17-523/"),("19 Miss. Admin. Code Pt. 1, R. 36.10","https://www.law.cornell.edu/regulations/mississippi/19-Miss-Code-R-SS-1-36-10")],
),
"oklahoma": dict(
 name="Oklahoma", abbr="OK", published="2026-12-01",
 title="Oklahoma Insurance Claim Help: 30/60-Day Rules, Suit Deadlines, Hail Claims",
 desc="Free Oklahoma insurance claim help: the 30- and 60-day deadlines in 36 O.S. 1250.6-.7, the 2-year wind and hail reporting rule, one-year suit clauses, bad faith and public adjuster rules.",
 h1="Insurance claim help in Oklahoma",
 lead="Oklahoma claims, especially hail and wind claims, often turn on two dates the policyholder controls: when the damage was reported and when suit was filed. Oklahoma lets property policies set a suit deadline as short as one year.",
 short="An Oklahoma insurer must <strong>acknowledge a claim within 30 days</strong> (36 O.S. 1250.6) and <strong>accept, deny or explain why it needs more time within 60 days</strong> of proof of loss, with the investigation generally capped at <strong>120 days</strong> (36 O.S. 1250.7). Wind and hail claims must be <strong>reported within two years</strong>. A property policy may require suit <strong>within one year</strong> of the loss (36 O.S. 3617), and Oklahoma courts enforce it.",
 agency="Oklahoma Insurance Department", phone="(800) 522-0071",
 complaint_url="https://www.oid.ok.gov/consumers/file-an-online-complaint/",
 deadlines=[
  ("Acknowledge your claim","Within 30 days after notification, unless it pays within that time.","36 O.S. 1250.6"),
  ("Answer your communications","Within 30 days when your communication reasonably suggests a response is expected.","36 O.S. 1250.4"),
  ("Accept or deny","Within 60 days of properly executed proofs of loss, or tell you further investigation is needed. A denial based on a policy provision must cite it in writing.","36 O.S. 1250.7(A)"),
  ("Finish investigating","Within 60 days of proof of loss unless not reasonably possible; generally no more than 120 days except suspected fraud or arson. The Commissioner can add 20 days after a declared catastrophe.","36 O.S. 1250.7(C)"),
  ("Your wind and hail report","Report wind or hail damage within two years. Your policy may require faster notice.","36 O.S. 1250.5(7)"),
  ("Your suit deadline","Whatever the policy says, but not less than 1 year from the date of loss. Many policies use 1 or 2 years.","36 O.S. 3617"),
 ],
 badfaith="""<p>Oklahoma recognized the bad-faith tort in <em>Christian v. American Home Assurance Co.</em> (1977): every insurer has an <strong>implied duty to deal fairly and act in good faith</strong> with its insured, and breaking it is a tort. To win, you generally must show you were covered and entitled to payment, the insurer had <strong>no reasonable basis</strong> for denying or delaying it, it did not deal fairly and in good faith, and that conduct caused your damages. A legitimate dispute over coverage or price is not bad faith by itself.</p>
<p>Oklahoma's Unfair Claims Settlement Practices Act sets the handling standards above but does not create its own right to sue. Bad-faith tort claims carry a <strong>two-year</strong> limitation that a federal court in 2025 treated as separate from a policy's one-year suit clause.</p>""",
 suit="""<p>Oklahoma is one of the states where a property policy <strong>can shorten</strong> the time to sue. 36 O.S. 3617 allows property policies to require suit within as little as <strong>one year from the date of loss</strong>, and Oklahoma courts enforce those clauses. Many policies use two years instead. Read the "Suit Against Us" or "Legal Action Against Us" condition today. Ongoing negotiation does not stop the clock.</p>""",
 pa="""<p>Oklahoma public adjusters must be licensed. You can <strong>cancel a public adjuster contract within three days</strong> of signing (36 O.S. 6216.2), a percentage-fee adjuster may not take any fee <strong>before claim proceeds are paid</strong> (36 O.S. 6223), and after a declared <strong>catastrophe</strong> the fee may not exceed <strong>10%</strong> of the settlement (36 O.S. 6218). A 2025 law also restricts soliciting or accepting an <strong>assignment of post-loss benefits</strong> for property damage (36 O.S. 1230).</p>""",
 extra=[("How long do I have to report hail damage in Oklahoma?","Oklahoma's 2022 amendment to 36 O.S. 1250.5(7) sets a two-year reporting deadline for wind and hail claims. Your policy may require notice sooner, so report as soon as you find the damage.")],
 related=[("/disaster-recovery/hail-damage-roof.html","Hail damage to your roof","What to document before you file"),("/research/appraisal.html","Appraisal and umpire","Resolving a dispute over the amount"),("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line")],
 sources=[("36 O.S. 1250.6","https://law.justia.com/codes/oklahoma/title-36/section-36-1250-6/"),("36 O.S. 1250.7","https://law.justia.com/codes/oklahoma/title-36/section-36-1250-7/"),("36 O.S. 3617","https://law.justia.com/codes/oklahoma/title-36/section-36-3617/"),("36 O.S. 6216.2 (public adjuster contracts)","https://law.justia.com/codes/oklahoma/2022/title-36/section-36-6216-2/"),("36 O.S. 6218 (catastrophes)","https://law.justia.com/codes/oklahoma/title-36/section-36-6218/"),("OID Bulletin 2025 law changes","https://www.oid.ok.gov/wp-content/uploads/2025/10/2025-10-16-25-1046-BUL-Formatted-Bulletin-PC-Changes.pdf")],
),
"colorado": dict(
 name="Colorado", abbr="CO", published="2026-12-01",
 title="Colorado Insurance Claim Help: 60-Day Rule, Double Damages, Hail Claims",
 desc="Free Colorado insurance claim help: the 60-day decision rule, two times the covered benefit for unreasonable delay, homeowner suit-deadline protection, public adjuster rules and where to complain.",
 h1="Insurance claim help in Colorado",
 lead="Colorado gives policyholders one of the strongest remedies in the country: when an insurer unreasonably delays or denies a covered benefit, it can owe two times that benefit plus your attorney's fees. Hail and wildfire claims make these rules matter every year.",
 short="A Colorado insurer must <strong>decide and pay within 60 days</strong> of a valid and complete claim unless there is a reasonable dispute (3 CCR 702-5-1-14). If it <strong>unreasonably delays or denies</strong> a covered benefit, you can sue for <strong>two times the covered benefit plus attorney's fees</strong> (C.R.S. 10-3-1115, -1116). A homeowner's policy <strong>cannot shorten</strong> the time to sue below the statute of limitations (C.R.S. 10-4-110.8(12)).",
 agency="Colorado Division of Insurance", phone="(303) 894-7490",
 complaint_url="https://doi.colorado.gov/for-consumers/file-a-complaint",
 deadlines=[
  ("Decide and pay","Within 60 days after receiving a valid and complete claim, unless there is a reasonable dispute and you have complied with the policy. Late payment can bring regulatory penalties.","3 CCR 702-5-1-14"),
  ("Send you a copy of your policy","A complete copy within 3 business days after you ask (homeowner's policies).","C.R.S. 10-4-110.8"),
  ("Answer your communications","Reasonably promptly. Colorado's unfair claim practices law sets no fixed day count for this step.","C.R.S. 10-3-1104(1)(h)"),
  ("Your depreciation deadline (total loss)","After a total loss of an owner-occupied home, you have at least 365 days after additional living expense coverage runs out to replace property and collect withheld depreciation.","C.R.S. 10-4-110.8(11)"),
  ("Your suit deadline","A homeowner's policy may not require suit sooner than the statute of limitations allows; contract claims generally have 3 years.","C.R.S. 10-4-110.8(12)"),
 ],
 badfaith="""<p>Colorado has two routes. The statutory claim under <strong>C.R.S. 10-3-1115 and -1116</strong> applies when an insurer delays or denies a covered benefit <strong>without a reasonable basis</strong>. You do not have to prove the insurer acted willfully, and the remedy is <strong>two times the covered benefit plus reasonable attorney's fees and costs</strong>. Courts have held that this award comes on top of the benefit itself, even if the insurer eventually paid it.</p>
<p>Colorado also recognizes a common-law <strong>bad-faith tort</strong>, which generally requires showing the insurer acted unreasonably and knew or recklessly disregarded that its conduct was unreasonable. Both depend on coverage: an insurer cannot unreasonably delay a benefit the policy does not cover.</p>""",
 suit="""<p>The Homeowner's Insurance Reform Act of 2013 added <strong>C.R.S. 10-4-110.8(12)</strong>: a homeowner's policy may not require you to sue within a period shorter than the statute of limitations. Breach-of-contract claims generally carry <strong>three years</strong>. That protection applies to homeowners; courts have declined to extend it to commercial-style policies such as some association policies. The statutory unreasonable-delay claim has its own clock, generally two years, so do not let a slow claim run past it.</p>""",
 pa="""<p>Colorado public adjusters must be licensed under C.R.S. 10-2-417. You may <strong>rescind the contract within 72 hours</strong> of signing, in writing (3 CCR 702-1-2-19). After a <strong>catastrophic disaster</strong>, the fee may not exceed <strong>10%</strong> of the settlement or proceeds (C.R.S. 10-2-417(4)); we did not find a percentage cap for ordinary claims, so compare fees before signing.</p>""",
 extra=[("Can I cancel a roofing contract in Colorado if my claim is denied?","Yes. Colorado law lets a property owner rescind a roofing contract to be paid from insurance proceeds within 72 hours after receiving written notice that the claim was denied in whole or in part (C.R.S. 6-22-104).")],
 related=[("/disaster-recovery/hail-damage-roof.html","Hail damage to your roof","What to document before you file"),("/research/recoverable-depreciation.html","Recoverable depreciation","Getting back what the insurer held back"),("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line")],
 sources=[("C.R.S. 10-3-1116","https://law.justia.com/codes/colorado/2021/title-10/article-3/part-11/section-10-3-1116"),("C.R.S. 10-4-110.8","https://law.justia.com/codes/colorado/2017/title-10/property-and-casualty-insurance/article-4/part-1/section-10-4-110.8"),("C.R.S. 10-2-417 (public adjusters)","https://colorado.public.law/statutes/crs_10-2-417"),("3 CCR 702-1-2-19 (public adjuster contracts)","https://www.law.cornell.edu/regulations/colorado/Article-3-CCR-702-1-2-19-5"),("C.R.S. 6-22-104 (roofing contracts)","https://codes.findlaw.com/co/title-6-consumer-and-commercial-affairs/co-rev-st-sect-6-22-104/")],
),
"kansas": dict(
 name="Kansas", abbr="KS", published="2026-12-01",
 title="Kansas Insurance Claim Help: Deadlines, Attorney's Fees, Complaints",
 desc="Free Kansas insurance claim help: the 10-working-day and 15-day claim rules, attorney's fees under K.S.A. 40-256 and 40-908, why Kansas has no first-party bad-faith tort, and where to complain.",
 h1="Insurance claim help in Kansas",
 lead="Kansas does not let homeowners sue their own insurer for the tort of bad faith. Instead, it shifts attorney's fees to the insurer in the right cases, which makes keeping a clean record of what you asked for, and when, especially important.",
 short="A Kansas insurer must <strong>acknowledge a claim within 10 working days</strong> and tell you whether it accepts or denies the claim <strong>within 15 days</strong> after proof of loss (K.A.R. 40-1-34). Kansas does <strong>not recognize a first-party bad-faith tort</strong>, but a court must award <strong>attorney's fees</strong> when the insurer refused to pay without just cause (K.S.A. 40-256), and K.S.A. 40-908 allows fees on fire, tornado, lightning and hail claims. Kansas public adjusters may work <strong>only on commercial policies</strong>.",
 agency="Kansas Insurance Department", phone="(800) 432-2484",
 complaint_url="https://www.insurance.kansas.gov/consumers/file-a-complaint",
 deadlines=[
  ("Acknowledge your claim","Within 10 working days of notice, unless it pays within that time.","K.A.R. 40-1-34, sec. 6(a)"),
  ("Answer your communications","Within 10 working days when your communication reasonably calls for a reply.","K.A.R. 40-1-34, sec. 6(c)"),
  ("Accept or deny","Within 15 days after receiving properly executed proof of loss, or explain why it needs more time.","K.A.R. 40-1-34"),
  ("Your suit deadline","5 years for written contracts, but Kansas courts may enforce a shorter, reasonable policy deadline. Read your policy.","K.S.A. 60-511"),
 ],
 badfaith="""<p>Kansas is one of the few states that does <strong>not</strong> let an insured sue its own insurer for the tort of bad faith; the Kansas Supreme Court reasoned in <em>Spencer v. Aetna</em> (1980) that statutory remedies are enough. Kansas does recognize bad faith in third-party liability claims.</p>
<p>The main statutory remedy is <strong>K.S.A. 40-256</strong>: when you win a judgment and the insurer refused to pay the full loss <strong>without just cause or excuse</strong>, the court must award a reasonable attorney's fee. A good-faith legal or factual dispute usually defeats that. For policies insuring property against <strong>fire, tornado, lightning or hail</strong>, <strong>K.S.A. 40-908</strong> can allow fees when you prevail, without the just-cause showing.</p>""",
 suit="""<p>Kansas gives <strong>five years</strong> for an action on a written contract (K.S.A. 60-511). Kansas courts have allowed parties to agree to a shorter time to sue as long as it does not violate public policy, so a policy's "suit within two years" clause may be enforced. Find the "Legal Action Against Us" or "Suit Against Us" condition in your policy and count from the date it names.</p>""",
 pa="""<p>Kansas licenses public adjusters under the Public Adjusters Licensing Act (K.S.A. 40-5501 et seq.), but the Kansas Insurance Department says a public adjuster may work <strong>only on a first-party claim under a commercial lines policy</strong>. For a homeowner's claim, your options are to handle it yourself, hire a Kansas attorney, or get independent repair estimates to support your numbers.</p>""",
 extra=[("Can I hire a public adjuster for my Kansas home claim?","No. Kansas public adjusters may only handle first-party claims under commercial lines policies. A Kansas attorney can represent you, and a contractor's written estimate can support your claim amount.")],
 related=[("/disaster-recovery/hail-damage-roof.html","Hail damage to your roof","What to document before you file"),("/research/appraisal.html","Appraisal and umpire","Resolving a dispute over the amount"),("/research/public-adjuster-vs-attorney.html","Public adjuster vs. attorney","Why Kansas homeowners need a lawyer")],
 sources=[("K.A.R. 40-1-34 (compilation)","https://insurance.ks.gov/documents/department/regulations-adopted/article-1/40-1-34-attachment1.pdf"),("K.S.A. 40-256","https://law.justia.com/codes/kansas/2021/chapter-40/article-2/section-40-256/"),("K.S.A. 60-511","https://ksrevisor.gov/statutes/chapters/ch60/060_005_0011.html"),("Kansas Insurance Department: public adjusters","https://www.insurance.kansas.gov/licensing/public-adjusters")],
),
"missouri": dict(
 name="Missouri", abbr="MO", published="2026-12-01",
 title="Missouri Insurance Claim Help: Vexatious Refusal, 15-Day Rule, Complaints",
 desc="Free Missouri insurance claim help: the 10- and 15-working-day claim rules, the vexatious refusal penalty and attorney's fees, why policies cannot shorten your time to sue, and where to complain.",
 h1="Insurance claim help in Missouri",
 lead="Missouri's main weapon for policyholders is the vexatious refusal statute: a penalty plus attorney's fees when an insurer refuses to pay without reasonable cause. Missouri also voids any policy clause that shortens your time to sue.",
 short="A Missouri insurer must <strong>acknowledge a claim within 10 working days</strong> and <strong>accept or deny within 15 working days</strong> after proof of loss, with written updates every 45 days if it needs more time (20 CSR 100-1.030, -1.050). Refusing to pay <strong>without reasonable cause or excuse</strong> can add a penalty of <strong>20% of the first $1,500 and 10% of the rest</strong>, plus attorney's fees (RSMo 375.420). Any policy clause that limits the time to sue is <strong>void</strong> (RSMo 431.030).",
 agency="Missouri Department of Commerce and Insurance", phone="(573) 751-4126",
 complaint_url="https://dci.mo.gov/consumer-complaints",
 deadlines=[
  ("Acknowledge your claim","Within 10 working days of notice, unless it pays within that time.","20 CSR 100-1.030(1)"),
  ("Answer your communications","Within 10 working days when your communication reasonably suggests a reply is expected.","20 CSR 100-1.030"),
  ("Send claim forms","Within 15 days of your request.","20 CSR 100-1.030(3)"),
  ("Accept or deny","Within 15 working days after receiving properly executed proof of loss; a denial must be in writing and cite the policy provisions relied on.","20 CSR 100-1.050"),
  ("Status updates","If the investigation is not finished, a written notice explaining why, and again every 45 days.","20 CSR 100-1.050"),
  ("Your suit deadline","Any policy clause limiting the time to sue is void; claims on a written promise to pay money generally have 10 years.","RSMo 431.030; 516.110"),
 ],
 badfaith="""<p>Missouri policyholders usually rely on the <strong>vexatious refusal</strong> statutes, RSMo 375.296 and 375.420. If the insurer refused to pay a covered loss <strong>without reasonable cause or excuse</strong>, the court or jury may add damages of up to <strong>20% of the first $1,500</strong> of the loss and <strong>10% of the amount above $1,500</strong>, plus a <strong>reasonable attorney's fee</strong>. Courts have pointed to things like denying a claim without explanation and inadequate investigation; a genuine open question of fact or law can defeat the penalty.</p>
<p>Missouri generally does not recognize a separate bad-faith tort for an insurer's refusal to pay its own insured's claim, so the vexatious refusal statute is the main extra-contractual remedy. County and farmers' mutual insurers organized under Chapter 380 are exempt from it.</p>""",
 suit="""<p>Missouri is unusually protective here. <strong>RSMo 431.030</strong> makes void any contract term that directly or indirectly limits the time to sue, and courts apply it to insurance policies. Actions on a written promise to pay money generally have <strong>ten years</strong> under RSMo 516.110. A "suit within one year" clause in your policy does not bind you, though waiting that long would weaken almost any claim.</p>""",
 pa="""<p>Missouri public adjusters must be licensed under Chapter 325, and their contracts must disclose your right to <strong>cancel within three days</strong> of signing (20 CSR 700-2.300). We did not find a general percentage cap on fees in current Missouri law, so compare fees and read the contract before signing.</p>""",
 extra=[("How much is the Missouri vexatious refusal penalty?","Up to 20% of the first $1,500 of the loss and 10% of the loss above $1,500, plus a reasonable attorney's fee, when the insurer refused to pay without reasonable cause or excuse (RSMo 375.420).")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/sworn-proof-of-loss.html","Sworn proof of loss","Starting Missouri's 15-working-day clock"),("/disaster-recovery/hail-damage-roof.html","Hail damage to your roof","What to document before you file")],
 sources=[("RSMo 375.420","https://revisor.mo.gov/main/OneSection.aspx?section=375.420"),("RSMo 431.030","https://revisor.mo.gov/main/OneSection.aspx?section=431.030"),("RSMo 516.110","https://www.revisor.mo.gov/main/OneSection.aspx?section=516.110"),("20 CSR 100-1 (claims practices)","https://sos.mo.gov/adrules/csr/current/20csr/20c100-1.pdf")],
),
"tennessee": dict(
 name="Tennessee", abbr="TN", published="2026-12-01",
 title="Tennessee Insurance Claim Help: 60-Day Demand, 25% Penalty, Suit Deadlines",
 desc="Free Tennessee insurance claim help: the 30- and 60-day claim rules, the 25% bad-faith penalty after a formal demand, how policy suit deadlines are counted, public adjuster fee limits and complaints.",
 h1="Insurance claim help in Tennessee",
 lead="Tennessee's bad-faith remedy is statutory and procedural: a formal demand, a 60-day wait, and then a penalty of up to 25%. Tennessee also enforces short suit deadlines in policies, so the calendar matters as much as the merits.",
 short="A Tennessee insurer must <strong>acknowledge a claim within 30 days</strong> and <strong>accept or deny within 60 days</strong> of proof of loss, then <strong>pay within 30 days</strong> after affirming liability (Tenn. Comp. R. & Regs. 0780-01-05). If it refuses to pay <strong>within 60 days after a formal demand</strong> and the refusal was not in good faith, it can owe up to <strong>25%</strong> more (Tenn. Code 56-7-105). Tennessee <strong>enforces</strong> a policy's shorter suit deadline.",
 agency="Tennessee Department of Commerce and Insurance", phone="(800) 342-4029",
 complaint_url="https://www.tn.gov/commerce/insurance/consumer-resources/file-a-complaint.html",
 deadlines=[
  ("Acknowledge your claim","Within 30 days of notice, unless it pays within that time.","Tenn. Comp. R. & Regs. 0780-01-05-.07"),
  ("Answer your communications","Within 30 days when your communication reasonably suggests a reply is expected.","Tenn. Comp. R. & Regs. 0780-01-05-.07"),
  ("Accept or deny","Within 60 days after receiving proof of loss, or explain within that time why it needs more; then a status letter every 60 days.","Tenn. Comp. R. & Regs. 0780-01-05-.08"),
  ("Pay","Within 30 days after affirming liability, if the amount is determined and not in dispute.","Tenn. Comp. R. & Regs. 0780-01-05-.08"),
  ("Bad-faith demand window","Wait 60 days after a formal demand before suing for the penalty, unless the insurer refuses sooner.","Tenn. Code 56-7-105"),
  ("Your suit deadline","Whatever the policy says (often one year), counted from when the policy's settlement period ends or from an earlier denial.","Policy; Tennessee case law"),
 ],
 badfaith="""<p>Tennessee does <strong>not</strong> recognize a common-law bad-faith tort between an insurer and its own insured. The remedy is <strong>Tenn. Code 56-7-105</strong>, which adds up to <strong>25%</strong> of the loss when the insurer refuses in bad faith to pay. Courts require that (1) the policy became due and payable, (2) you made a <strong>formal demand</strong> for payment, (3) you <strong>waited 60 days</strong> after the demand before suing (unless the insurer refused earlier), and (4) the refusal was not in good faith. Courts demand strict compliance with the demand step.</p>""",
 suit="""<p>Tennessee courts have long held that a <strong>policy's suit deadline is valid and enforceable</strong>, and many policies say one year. The clock usually does not start on the date of loss: when the policy gives the insurer a settlement period (often 60 days after proof of loss) during which you cannot sue, the deadline starts when that period ends, or earlier if the insurer denies the claim first. A Tennessee court summarized one policy as giving <strong>one year plus sixty days</strong>. Get your proof of loss in on time and calendar both dates.</p>""",
 pa="""<p>Tennessee public adjusters must be licensed under the Public Adjuster Licensing Act. If you sign <strong>before</strong> the insurer makes a settlement offer, the fee may not exceed <strong>15%</strong> of the settlement; a lower limit applies to contracts signed after an offer (Tenn. Code 56-6-913). You can <strong>rescind within three business days</strong> of signing (Tenn. Code 56-6-914).</p>""",
 extra=[("What is a formal demand under Tennessee's bad-faith statute?","A clear written demand for payment of the amount owed under the policy. After it, you must wait 60 days before suing for the 25% penalty unless the insurer refuses sooner. Courts read the requirement strictly, so keep proof of the date it was received.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/sworn-proof-of-loss.html","Sworn proof of loss","The document that starts the clocks"),("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted")],
 sources=[("Tenn. Code 56-7-105","https://law.justia.com/codes/tennessee/2010/title-56/chapter-7/part-1/56-7-105"),("Tenn. Comp. R. & Regs. 0780-01-05-.08","https://www.law.cornell.edu/regulations/tennessee/Tenn-Comp-R-Regs-0780-01-05-.08"),("Tenn. Code 56-6-913 (public adjuster fees)","https://law.justia.com/codes/tennessee/2010/title-56/chapter-6/part-9/56-6-913"),("Meyers v. Farmers Aid Ass'n (Tenn. Ct. App. 2014)","https://law.justia.com/cases/tennessee/court-of-appeals/2014/e2013-02585-coa-r9-cv.html")],
),
"arkansas": dict(
 name="Arkansas", abbr="AR", published="2026-12-01",
 title="Arkansas Insurance Claim Help: 12% Penalty, 5-Year Suit Rule, Complaints",
 desc="Free Arkansas insurance claim help: Rule 43 claim deadlines, the 12% penalty and attorney's fees under Ark. Code 23-79-208, the 5-year suit rule, the bad-faith standard, and why public adjusters cannot operate.",
 h1="Insurance claim help in Arkansas",
 lead="Arkansas pairs a strong penalty statute with a policyholder-friendly suit deadline. An insurer that does not pay on time after demand can owe 12% plus attorney's fees, and a property policy cannot cut your five years to sue.",
 short="An Arkansas insurer must <strong>acknowledge a claim within 15 working days</strong>, send proof-of-loss forms <strong>within 20 days</strong>, and <strong>accept or deny within 15 working days</strong> after proof of loss (Rule 43). If it fails to pay within the policy's time after demand, it owes the loss plus <strong>12% and attorney's fees</strong>, if your recovery is within 20% of what you demanded (Ark. Code 23-79-208). A property policy <strong>cannot shorten</strong> the <strong>five-year</strong> suit period (Ark. Code 23-79-202). Public adjusters <strong>cannot operate</strong> in Arkansas.",
 agency="Arkansas Insurance Department", phone="(800) 852-5494",
 complaint_url="https://www.insurance.arkansas.gov/consumer-services/consumer-services/",
 deadlines=[
  ("Acknowledge your claim","Within 15 working days of notice, unless it pays within that time.","Ark. Ins. Rule 43, sec. 7(a)"),
  ("Send proof-of-loss forms","Within 20 calendar days after the loss is reported, or it waives the proof-of-loss requirement.","Ark. Code 23-79-126; Rule 43"),
  ("Answer your communications","Within 15 working days when your communication reasonably calls for a reply.","Ark. Ins. Rule 43, sec. 7(c)"),
  ("Finish investigating","Within 45 days after notice of the claim unless not reasonably possible; then written updates every 45 days.","Ark. Ins. Rule 43, secs. 8-9"),
  ("Accept or deny","Within 15 working days after receiving properly executed proof of loss.","Ark. Ins. Rule 43, sec. 9(a)"),
  ("Your suit deadline","5 years on a property policy; any policy clause requiring suit sooner is void.","Ark. Code 23-79-202; 16-56-111"),
 ],
 badfaith="""<p>Arkansas's most-used remedy is <strong>Ark. Code 23-79-208</strong>: when an insurer fails to pay a covered loss within the time the policy specifies <strong>after demand</strong>, it owes the loss plus <strong>12%</strong> and <strong>reasonable attorney's fees</strong>. The insurer's good faith in contesting coverage is not a defense. The catch: your recovery must be <strong>within 20% of the amount you demanded</strong>, so an inflated demand can cost you the penalty.</p>
<p>Arkansas also recognizes a first-party <strong>bad-faith tort</strong>, but the bar is high. Under <em>Aetna v. Broadway Arms</em> (1983), you must show <strong>affirmative misconduct</strong> that was dishonest, malicious or oppressive, without a good-faith defense, in an attempt to avoid paying. A mistaken or slow denial alone is not enough.</p>""",
 suit="""<p><strong>Ark. Code 23-79-202</strong> lets you sue on a property insurance claim at any time within the period for actions on written promises, which is <strong>five years</strong> (Ark. Code 16-56-111), and voids any policy provision requiring suit sooner. A "suit within one year" clause does not bind you on a property policy, but the 12% penalty and your evidence both favor acting well before that.</p>""",
 pa="""<p>Arkansas has <strong>no license for public adjusters</strong>, and state law says no one may adjust claims without a license, so public adjusters <strong>cannot legally operate</strong> in Arkansas. A 2011 bill to license them did not pass. Your options are to handle the claim yourself, hire an Arkansas attorney, or get independent repair estimates to support your numbers.</p>""",
 extra=[("How does the Arkansas 12% penalty work?","If the insurer fails to pay a covered loss within the time in the policy after you demand payment, it owes 12% of the loss plus reasonable attorney's fees, as long as what you recover is within 20% of what you demanded (Ark. Code 23-79-208).")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/underpaid-claim.html","Underpaid claim","Building a demand that holds up"),("/research/public-adjuster-vs-attorney.html","Public adjuster vs. attorney","Why Arkansas is different")],
 sources=[("Ark. Code 23-79-208","https://law.justia.com/codes/arkansas/2012/title-23/subtitle-3/chapter-79/subchapter-2/section-23-79-208/"),("Ark. Code 23-79-202","https://law.justia.com/codes/arkansas/2020/title-23/subtitle-3/chapter-79/subchapter-2/section-23-79-202/"),("Arkansas Insurance Rule 43","https://www.law.cornell.edu/regulations/arkansas/054-00-00-Ark-Code-R-008"),("Aetna v. Broadway Arms (1983)","https://case-law.vlex.com/vid/aetna-cas-and-sur-887776492")],
),
"california": dict(
 name="California", abbr="CA", published="2026-12-01",
 title="California Insurance Claim Help: 40-Day Decision Rule, Bad Faith, Suit Deadlines",
 desc="Free California insurance claim help: the 15- and 40-day Fair Claims rules, the bad-faith tort, the 12-month suit clause and how it is tolled, public adjuster contract rights and how to complain to the CDI.",
 h1="Insurance claim help in California",
 lead="California has some of the most detailed claim-handling rules in the country and a strong bad-faith tort. The suit deadline in your policy is short, but it pauses while the insurer is handling your claim.",
 short="A California insurer must <strong>acknowledge a claim and begin investigating within 15 days</strong> and <strong>accept or deny within 40 days</strong> of proof of claim, with written updates <strong>every 30 days</strong> if it needs more time (10 CCR 2695.5, 2695.7). It must <strong>pay undisputed amounts within 30 days</strong>. California recognizes a <strong>bad-faith tort</strong>. The policy's <strong>12-month suit clause is tolled</strong> from notice until a written denial.",
 agency="California Department of Insurance", phone="(800) 927-4357",
 complaint_url="https://www.insurance.ca.gov/01-consumers/101-help/",
 deadlines=[
  ("Acknowledge, send forms, start investigating","Within 15 calendar days of notice of the claim.","10 CCR 2695.5(e)"),
  ("Answer your communications","Within 15 calendar days when your communication reasonably suggests a reply is expected.","10 CCR 2695.5(b)"),
  ("Accept or deny","Within 40 days after receiving proof of claim; if it needs more time, it must say why in writing.","10 CCR 2695.7(b)"),
  ("Status updates","Every 30 days in writing while more time is needed.","10 CCR 2695.7(c)(1)"),
  ("Pay","Within 30 days after accepting the claim, for amounts not in dispute.","10 CCR 2695.7(h)"),
  ("Your suit deadline","12 months from the loss, paused from notice until written denial; 24 months for many losses tied to a declared state of emergency.","Ins. Code 2071; Prudential-LMI v. Superior Court (1990)"),
 ],
 badfaith="""<p>California recognizes a <strong>tort of bad faith</strong> when an insurer unreasonably withholds benefits owed under the policy (<em>Gruenberg v. Aetna</em>, 1973). A successful claim can recover damages beyond the policy benefits, and under <em>Brandt v. Superior Court</em> (1985) the attorney's fees spent recovering the benefits themselves. A genuine dispute over coverage or value is usually a defense, so document why the insurer's position was unreasonable, not just wrong.</p>
<p>The Fair Claims Settlement Practices Regulations (10 CCR 2695) set the deadlines above. Violations do not create a separate lawsuit on their own, but they are strong evidence in a complaint to the CDI and in a bad-faith case.</p>""",
 suit="""<p>Most California property policies follow Ins. Code 2071 and require suit <strong>within 12 months</strong> after the loss. Under <em>Prudential-LMI v. Superior Court</em> (1990) that period is <strong>equitably tolled</strong> from when you give notice until the insurer <strong>formally denies</strong> the claim in writing. For many losses related to a <strong>declared state of emergency</strong>, the period is <strong>24 months</strong>. Keep the denial letter; the clock restarts from it.</p>""",
 pa="""<p>California public adjusters must be licensed by the CDI and must use a written contract on an approved form. You can <strong>cancel within five calendar days</strong> without penalty, other than repaying documented out-of-pocket emergency expenses the adjuster advanced (Ins. Code 15027). A 2025 bill to cap disaster-claim fees (AB 597) stalled in committee; check the current law before signing.</p>""",
 extra=[("Does the 12-month suit deadline in a California policy start on the date of loss?","It starts at the loss, but California courts pause it from the day you report the claim until the insurer denies it in writing. The time before you reported and the time after the denial both count.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/underpaid-claim.html","Underpaid claim","Building a demand that holds up")],
 sources=[("10 CCR 2695.7","https://www.law.cornell.edu/regulations/california/10-CCR-2695-7"),("10 CCR 2695.5","https://www.law.cornell.edu/regulations/california/10-CCR-2695-5"),("Ins. Code 15027","https://california.public.law/codes/ca_ins_code_section_15027"),("CDI consumer help","https://www.insurance.ca.gov/01-consumers/101-help/")],
),
"indiana": dict(
 name="Indiana", abbr="IN", published="2026-12-01",
 title="Indiana Insurance Claim Help: Bad Faith, 2-Year Suit Minimum, Complaints",
 desc="Free Indiana insurance claim help: the unfair claim practices statute, the Erie v. Hickman bad-faith standard, why a policy cannot give you less than two years to sue, public adjusters and IDOI complaints.",
 h1="Insurance claim help in Indiana",
 lead="Indiana's claim rules are written as reasonable-promptness standards rather than day counts, so a paper trail matters. Indiana does recognize a bad-faith tort, and the law sets a floor under the suit deadline in your policy.",
 short="Indiana requires insurers to <strong>act reasonably promptly</strong> on claim communications and to <strong>affirm or deny within a reasonable time</strong> after proof of loss (IC 27-4-1-4.5). A first-party <strong>bad-faith tort</strong> exists, but you must prove conscious wrongdoing (<em>Erie v. Hickman</em>, 1993). A policy clause giving you <strong>less than two years</strong> to sue is <strong>void</strong> (IC 27-1-13-17).",
 agency="Indiana Department of Insurance", phone="(800) 622-4461",
 complaint_url="https://www.in.gov/idoi/consumer-services/file-an-insurance-company-complaint/",
 deadlines=[
  ("Acknowledge and act on communications","Reasonably promptly; Indiana's statute sets no fixed day count.","IC 27-4-1-4.5(2)"),
  ("Affirm or deny coverage","Within a reasonable time after you complete the policy's proof-of-loss requirements.","IC 27-4-1-4.5(5)"),
  ("Insurer's reply to an IDOI complaint","20 business days after the Department sends it your complaint.","IDOI complaint process"),
  ("Bad-faith claim","Generally 2 years from when the claim accrues.","IC 34-11-2-4"),
  ("Your suit deadline","Whatever the policy says, but never less than 2 years; a shorter clause is void.","IC 27-1-13-17"),
 ],
 badfaith="""<p>Indiana recognizes a <strong>first-party bad-faith tort</strong>. In <em>Erie Insurance Co. v. Hickman</em> (1993), the Indiana Supreme Court listed examples: an unfounded refusal to pay, unfounded delay, deceiving the insured, and exercising an unfair advantage to pressure a settlement. The bar is high: you must show <strong>conscious wrongdoing</strong> by <strong>clear and convincing evidence</strong>. A good-faith dispute or a mistake is not enough.</p>
<p>The unfair claim settlement practices statute (IC 27-4-1-4.5) does not give you a separate lawsuit, but violations support a complaint to the IDOI.</p>""",
 suit="""<p>Indiana courts generally enforce a policy's suit deadline, but <strong>IC 27-1-13-17</strong> voids any policy provision that requires suit in <strong>less than two years</strong>. In <em>State Farm v. Riddell</em> (Ind. Ct. App. 2013) the court held that statute does not create a two-year default when the policy's clause is invalid. Read the "Suit Against Us" condition in your policy and calendar it.</p>""",
 pa="""<p>Indiana public adjusters need a <strong>certificate of authority</strong> from the commissioner (IC 27-1-27). The contract may not let the adjuster collect a fee before the insurer has paid, or take the entire fee out of the first payment when the claim will be paid in installments (IC 27-1-27-15). A public adjuster can file an IDOI complaint for you only with your written consent.</p>""",
 extra=[("Can my Indiana policy give me only one year to sue?","No. Indiana voids any policy clause that requires suit in less than two years (IC 27-1-13-17). Check your policy for the exact wording and file well before the deadline.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/sworn-proof-of-loss.html","Sworn proof of loss","The document that starts the clocks")],
 sources=[("IDOI: file a complaint","https://www.in.gov/idoi/consumer-services/file-an-insurance-company-complaint/"),("IC 27-1-27 (public adjusters)","https://law.justia.com/codes/indiana/2012/title27/article1/chapter27"),("State Farm v. Riddell (Ind. Ct. App. 2013)","https://caseclips.courts.in.gov/2013/02/21/state-farm-v-riddell"),("IC 27-1-27-15","https://codes.findlaw.com/in/title-27-insurance/in-code-sect-27-1-27-15/")],
),
"wisconsin": dict(
 name="Wisconsin", abbr="WI", published="2026-12-01",
 title="Wisconsin Insurance Claim Help: 30-Day Payment Rule, Interest, Bad Faith",
 desc="Free Wisconsin insurance claim help: when a claim becomes overdue and earns interest, the bad-faith tort, the short statutory suit deadline for property claims, public adjuster contract rules and OCI complaints.",
 h1="Insurance claim help in Wisconsin",
 lead="Wisconsin sets the suit deadline for property claims by statute, and it is short. The state also has a payment rule with built-in interest and a well-established bad-faith tort.",
 short="A Wisconsin claim is <strong>overdue if not paid within 30 days</strong> after the insurer has written notice of a covered loss and its amount, and overdue amounts bear <strong>7.5% simple interest</strong> unless the insurer had reasonable proof it was not responsible (Wis. Stat. 628.46). Wisconsin recognizes a <strong>bad-faith tort</strong>. Suit on a fire, windstorm or hail policy must start <strong>within 12 months after the loss</strong> (Wis. Stat. 631.83).",
 agency="Wisconsin Office of the Commissioner of Insurance", phone="(800) 236-8517",
 complaint_url="https://oci.wi.gov/Complaints",
 deadlines=[
  ("Acknowledge and act on communications","Promptly; the rule sets reasonable-time standards rather than day counts.","Wis. Admin. Code Ins 6.11"),
  ("Accept or deny","Within a reasonable time after proof of loss is completed.","Wis. Admin. Code Ins 6.11(3)(a)"),
  ("Pay","Within 30 days after written notice of the covered loss and its amount; after that it is overdue and earns 7.5% interest.","Wis. Stat. 628.46"),
  ("Your suit deadline","12 months after the inception of the loss on fire policies, including windstorm and hail; a policy cannot shorten it.","Wis. Stat. 631.83(1)(a), (3)"),
 ],
 badfaith="""<p>Wisconsin recognizes a <strong>first-party bad-faith tort</strong> (<em>Anderson v. Continental Insurance</em>, 1978). You must show the insurer had <strong>no reasonable basis</strong> for denying or delaying the claim and <strong>knew or recklessly disregarded</strong> that. If the claim was <strong>fairly debatable</strong>, there is no bad faith.</p>
<p>Separately, Wis. Stat. 628.46 adds <strong>7.5% simple interest</strong> on overdue payments, unless the insurer had reasonable proof it was not responsible. Courts treat that statute as independent of the tort.</p>""",
 suit="""<p>Wisconsin's statute, not your policy, sets the clock for property claims: an action on a <strong>fire insurance policy</strong>, including riders and endorsements and separate <strong>windstorm or hail</strong> policies, must be started <strong>within 12 months after the inception of the loss</strong> (Wis. Stat. 631.83(1)(a)). Courts read "inception" as the <strong>date the loss occurred</strong>, not when you discovered it. A policy may not shorten a statutory period.</p>""",
 pa="""<p>Wisconsin regulates public adjusters under Wis. Stat. ch. 629. <strong>Nonresident</strong> public adjusters must register with OCI; registration is <strong>optional for Wisconsin residents</strong>, so not every legitimate adjuster appears on the list. The contract must disclose the compensation, let you <strong>void it within five days</strong> of signing and tell you how to complain to OCI. The adjuster cannot be paid before you receive payment from the insurer.</p>""",
 extra=[("When does Wisconsin's 12-month suit deadline start?","On the date the loss happened, not the date you found the damage. Wisconsin courts read 'inception of the loss' in Wis. Stat. 631.83 that way, so calendar it from the storm or fire date.")],
 related=[("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/underpaid-claim.html","Underpaid claim","Building a demand that holds up")],
 sources=[("Wis. Stat. 628.46","https://docs.legis.wisconsin.gov/statutes/statutes/628/iv"),("Wis. Stat. 631.83","https://docs.legis.wisconsin.gov/statutes/statutes/631/iii/83"),("Wis. Stat. ch. 629 (public adjusters)","https://docs.legis.wisconsin.gov/statutes/statutes/629.pdf"),("OCI: avoid public adjuster scams","https://oci.wi.gov/PubAdjusterScam")],
),
"new-york": dict(
 name="New York", abbr="NY", published="2026-12-01",
 title="New York Insurance Claim Help: 15-Business-Day Rules, 2-Year Suit Clause, DFS",
 desc="Free New York insurance claim help: Regulation 64 deadlines, why New York has no first-party bad-faith tort but allows consequential damages, the two-year policy suit clause, the 12.5% public adjuster fee cap and DFS complaints.",
 h1="Insurance claim help in New York",
 lead="New York's Regulation 64 counts most claim deadlines in business days. New York does not recognize a separate bad-faith tort for your own policy, so contract damages and the suit deadline in your policy carry more weight.",
 short="A New York insurer must <strong>acknowledge a claim within 15 business days</strong>, <strong>begin investigating within 15 business days</strong>, and <strong>accept or reject in writing within 15 business days</strong> after receiving proof of loss and the items it requested (11 NYCRR 216). There is <strong>no independent first-party bad-faith tort</strong>, but <strong>consequential damages</strong> can be recovered for breach (<em>Bi-Economy</em>, 2008). Courts enforce a policy's <strong>two-year</strong> suit clause.",
 agency="New York State Department of Financial Services", phone="(800) 342-3736",
 complaint_url="https://www.dfs.ny.gov/complaint",
 deadlines=[
  ("Acknowledge your claim","Within 15 business days of notice, unless it pays within that time.","11 NYCRR 216.4"),
  ("Answer your communications","Within 15 business days when a reply is reasonably expected.","11 NYCRR 216.4"),
  ("Begin investigating","Within 15 business days of notice.","11 NYCRR 216.5"),
  ("Accept or reject","Within 15 business days after receiving proof of loss and requested items (30 if arson is suspected); if it needs more time, it must say why.","11 NYCRR 216.6(c)"),
  ("Your suit deadline","Usually 2 years from the loss under the policy; the 6-year contract period applies only if the policy has no shorter clause.","Policy; Farage (N.Y. 2024)"),
 ],
 badfaith="""<p>New York does <strong>not</strong> recognize an independent tort for an insurer's bad-faith handling of a first-party claim. But in <em>Bi-Economy Market v. Harleysville</em> (2008), the Court of Appeals held a policyholder can recover <strong>consequential damages</strong> beyond the policy limits for breach of the implied covenant of good faith, when those damages were within the parties' contemplation when the policy was issued. Regulation 64 violations do not create a private lawsuit but support a DFS complaint.</p>""",
 suit="""<p>New York's general contract period is <strong>six years</strong>, but a policy may shorten it, and New York courts <strong>enforce</strong> the common <strong>two-year</strong> "suit against us" clause (affirmed by the Court of Appeals in 2024). Read your policy's clause; the clock usually runs from the date of loss.</p>""",
 pa="""<p>New York licenses public adjusters. The fee may not exceed <strong>12.5% of the recovery</strong> for the adjuster's services; a fee up to 20% is allowed on a supplemental claim only if the total stays within 12.5% of the full payment (11 NYCRR 25.7). You can <strong>cancel until midnight of the third business day</strong> after signing (11 NYCRR 25.8).</p>""",
 extra=[("Can I sue my New York insurer for bad faith?","Not as a separate tort for your own claim. You sue for breach of contract, and New York lets you recover foreseeable consequential damages beyond the policy amount (Bi-Economy, 2008). Mind the policy's two-year suit clause.")],
 related=[("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/sworn-proof-of-loss.html","Sworn proof of loss","The document that starts the clocks"),("/research/public-adjuster-vs-attorney.html","Public adjuster vs. attorney","Who to hire, and when")],
 sources=[("11 NYCRR 25.7 (public adjuster fees)","https://regulations.justia.com/states/new-york/title-11/chapter-ii/part-25/section-25-7"),("11 NYCRR 25.8 (right to cancel)","https://regulations.justia.com/states/new-york/title-11/chapter-ii/part-25/section-25-8"),("DFS: adjusters and appraisers","https://www.dfs.ny.gov/consumers/disaster_flood/adjusters_appraisers_umpires"),("DFS complaints","https://www.dfs.ny.gov/complaint")],
),
"illinois": dict(
 name="Illinois", abbr="IL", published="2026-12-01",
 title="Illinois Insurance Claim Help: Section 155 Penalty, Suit Tolling, 10% Adjuster Cap",
 desc="Free Illinois insurance claim help: the 15-working-day claim rules, the Section 155 penalty for vexatious delay, how a policy's suit deadline is tolled, the 10% public adjuster cap on home claims and IDOI complaints.",
 h1="Insurance claim help in Illinois",
 lead="Illinois's main remedy for unreasonable claim handling is a statutory penalty, Section 155, rather than a broad tort. Illinois also pauses the suit clock in your policy while your claim is being decided.",
 short="An Illinois insurer must <strong>acknowledge and respond within 15 working days</strong> (50 Ill. Adm. Code 919.40) and <strong>pay undisputed amounts within 30 days</strong> after affirming liability (919.50). If its delay or denial is <strong>vexatious and unreasonable</strong>, a court can add <strong>attorney's fees</strong> plus a penalty of up to <strong>60% of the recovery or $60,000</strong> (215 ILCS 5/155). The policy's suit deadline is <strong>tolled</strong> while the claim is pending (215 ILCS 5/143.1).",
 agency="Illinois Department of Insurance", phone="(877) 527-9431",
 complaint_url="https://idoi.illinois.gov/consumers/understanding-complaint-process.html",
 deadlines=[
  ("Acknowledge and respond","Within 15 working days of a claim or a communication that calls for a reply.","50 Ill. Adm. Code 919.40"),
  ("Pay","Within 30 days after affirming liability, for amounts not in dispute.","50 Ill. Adm. Code 919.50"),
  ("Section 155 penalty","Available when the insurer's delay or refusal is vexatious and unreasonable.","215 ILCS 5/155"),
  ("Your suit deadline","Whatever the policy says (often one year), but paused from when you file proof of loss until the insurer denies in writing.","215 ILCS 5/143.1"),
 ],
 badfaith="""<p><strong>215 ILCS 5/155</strong> lets a court award <strong>attorney's fees and costs</strong> plus an extra amount, up to <strong>60% of what you recover or $60,000</strong> among the statute's options, when the insurer's delay or refusal to pay was <strong>vexatious and unreasonable</strong>. A bona fide coverage dispute is a defense. Illinois courts treat Section 155 as the main remedy for unreasonable claim handling, though separate claims such as fraud may still be available on the right facts.</p>""",
 suit="""<p>Many Illinois property policies require suit within <strong>one year</strong>. Under <strong>215 ILCS 5/143.1</strong>, that period is <strong>tolled</strong> from the date you file proof of loss until the insurer <strong>denies the claim in whole or in part</strong>. Send your proof of loss in writing and keep proof of the date; the clock restarts at the denial.</p>""",
 pa="""<p>Illinois licenses public adjusters. Fees are capped at <strong>10%</strong> of the settlement on claims from a <strong>catastrophic event</strong> (unless the Director approves more in writing) and on claims for damage to a <strong>personal residence</strong> (215 ILCS 5/1570). The contract must state the fee and the applicable cap (215 ILCS 5/1575).</p>""",
 extra=[("What makes an Illinois insurer's conduct 'vexatious and unreasonable'?","Courts look at the whole picture: how long the delay was, whether the insurer had a real coverage dispute, and how the delay affected you. A genuine legal or factual dispute usually defeats a Section 155 penalty.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/sworn-proof-of-loss.html","Sworn proof of loss","The document that starts the clocks")],
 sources=[("215 ILCS 5/1570","https://lig.ilga.gov/legislation/ilcs/documents/021500050K1570.htm"),("215 ILCS 5/1575","https://www.ilga.gov/Documents/legislation/ilcs/documents/021500050K1575.htm"),("IDOI public adjuster contract checklist","https://idoi.illinois.gov/content/dam/soi/en/web/insurance/producers/documents/pa-contract-checklist.pdf"),("IDOI complaint process","https://idoi.illinois.gov/consumers/understanding-complaint-process.html")],
),
"pennsylvania": dict(
 name="Pennsylvania", abbr="PA", published="2026-12-01",
 title="Pennsylvania Insurance Claim Help: Bad Faith Statute, 1-Year Suit Rule, New Adjuster Caps",
 desc="Free Pennsylvania insurance claim help: the 10- and 15-working-day claim rules, the 42 Pa.C.S. 8371 bad-faith statute, the one-year suit rule, the 2026 public adjuster fee caps and how to complain.",
 h1="Insurance claim help in Pennsylvania",
 lead="Pennsylvania gives policyholders a bad-faith statute with punitive damages and fees, but enforces a short one-year suit deadline. A new 2026 law also caps public adjuster fees.",
 short="A Pennsylvania insurer must <strong>acknowledge a claim within 10 working days</strong> and <strong>accept or deny within 15 working days</strong> after proof of loss, with updates <strong>every 45 days</strong> if it needs more time (31 Pa. Code 146). Under <strong>42 Pa.C.S. 8371</strong>, bad faith can bring interest, <strong>punitive damages</strong> and <strong>attorney's fees</strong>. Courts enforce the <strong>one-year</strong> suit clause. Public adjuster fees are now capped at <strong>10%</strong> on catastrophic claims and <strong>20%</strong> on others.",
 agency="Pennsylvania Insurance Department", phone="(877) 881-6388",
 complaint_url="https://www.pa.gov/agencies/insurance/consumer-help-center/complaints-questions-help",
 deadlines=[
  ("Acknowledge your claim","Within 10 working days of notice, unless it pays within that time.","31 Pa. Code 146.5"),
  ("Send forms and answer communications","Within 10 working days.","31 Pa. Code 146.5"),
  ("Accept or deny","Within 15 working days after receiving properly executed proof of loss.","31 Pa. Code 146.7(a)(1)"),
  ("Status updates","If more time is needed, written notice, then every 45 days.","31 Pa. Code 146.6"),
  ("Your suit deadline","Usually 1 year from the loss under the policy.","40 P.S. 636; policy"),
 ],
 badfaith="""<p><strong>42 Pa.C.S. 8371</strong> lets a court that finds an insurer acted in bad faith toward its insured award <strong>interest</strong> at prime plus 3%, <strong>punitive damages</strong>, and <strong>court costs and attorney's fees</strong>. You must show by <strong>clear and convincing evidence</strong> that the insurer had <strong>no reasonable basis</strong> for denying benefits and knew or recklessly disregarded that. The Unfair Claims Settlement Practices rules (31 Pa. Code 146) do not create their own lawsuit, but violations are useful evidence.</p>""",
 suit="""<p>Pennsylvania's standard fire policy provisions (40 P.S. 636) and most homeowner policies require suit <strong>within one year</strong> after the loss, and Pennsylvania courts <strong>enforce</strong> that limit. A bad-faith claim under 8371 has its own, longer period, but the contract claim for the unpaid benefits can be lost after one year. Do not let negotiations run past the anniversary.</p>""",
 pa="""<p>Pennsylvania licenses public adjusters. A law signed <strong>October 22, 2026</strong> caps fees at <strong>10% for catastrophic claims</strong> and <strong>20% for other claims</strong>, adds pre-contract disclosures and expands cancellation rights for contracts signed after a disaster or major loss. Check the Insurance Department's guidance for when each part takes effect.</p>""",
 extra=[("How long do I have to sue my insurer in Pennsylvania?","Usually one year from the date of loss for the contract claim, because policies and the standard fire policy provisions say so and courts enforce them. A bad-faith claim under 42 Pa.C.S. 8371 has a longer period, but do not rely on it to recover unpaid benefits.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/public-adjuster-vs-attorney.html","Public adjuster vs. attorney","Who to hire, and when")],
 sources=[("PA Insurance Department: new public adjuster law (Oct 2026)","https://www.pa.gov/agencies/insurance/newsroom/shapiro-signs-new-public-adjuster-law-consumer-protection-reduced-fees"),("31 Pa. Code ch. 146","https://www.pacodeandbulletin.gov/Display/pacode?file=/secure/pacode/data/031/chapter146/chap146toc.html"),("PA complaints and help","https://www.pa.gov/agencies/insurance/consumer-help-center/complaints-questions-help")],
),
"michigan": dict(
 name="Michigan", abbr="MI", published="2026-12-01",
 title="Michigan Insurance Claim Help: 12% Penalty Interest, 1-Year Suit Rule, DIFS",
 desc="Free Michigan insurance claim help: the 30-day proof-of-loss rule, 12% penalty interest after 60 days, the one-year suit rule and how it is tolled, the 10% public adjuster cap and DIFS complaints.",
 h1="Insurance claim help in Michigan",
 lead="Michigan's strongest tool for slow claims is penalty interest written into the Insurance Code. The suit deadline is one year, but it pauses while the insurer is deciding your claim.",
 short="A Michigan insurer must <strong>tell you what proof of loss it needs within 30 days</strong> of your claim (MCL 500.2006(3)). If it does not pay within <strong>60 days</strong> after satisfactory proof of loss, the claim earns <strong>12% simple interest</strong>, even if reasonably in dispute (MCL 500.2006(4)). Suit must start within <strong>one year</strong>, <strong>tolled</strong> from notice until a formal denial (MCL 500.2833(1)(q)).",
 agency="Michigan Department of Insurance and Financial Services", phone="(517) 284-8800",
 complaint_url="https://www.michigan.gov/difs",
 deadlines=[
  ("Specify proof-of-loss materials","Within 30 days after receiving your claim, or the claim is treated as having satisfactory proof.","MCL 500.2006(3)"),
  ("Pay or face 12% interest","Benefits not paid within 60 days after satisfactory proof of loss bear 12% simple interest.","MCL 500.2006(4)"),
  ("Your suit deadline","1 year after the loss (or the policy period, if longer), paused from notice until formal denial.","MCL 500.2833(1)(q)"),
 ],
 badfaith="""<p>Michigan courts generally do <strong>not</strong> recognize a separate tort for an insurer's bad-faith handling of a first-party claim, and they limit damages for breach of an insurance contract (<em>Kewin v. Massachusetts Mutual</em>, 1980). The practical remedy is <strong>MCL 500.2006</strong>: <strong>12% simple interest</strong> on benefits not paid within 60 days after satisfactory proof of loss, which applies to first-party claims <strong>even if the claim was reasonably in dispute</strong>.</p>""",
 suit="""<p>Michigan's standard policy provisions require suit <strong>within one year</strong> after the loss, or after the policy period if longer, but that time is <strong>tolled</strong> from when you give notice of the loss until the insurer <strong>formally denies liability</strong> (MCL 500.2833(1)(q)). Keep the denial letter; it restarts the clock.</p>""",
 pa="""<p>Michigan licenses public adjusters, and residential contracts must use the state's required form. The total fee may not exceed <strong>10%</strong> of the amount the insurer pays in settlement of the loss. A contract signed <strong>within 48 hours</strong> after the loss can be <strong>voided for 10 days</strong> after signing (MCL 500.1226).</p>""",
 extra=[("Does Michigan's 12% interest apply if my insurer disputes the claim?","For first-party claims, yes. MCL 500.2006(4) applies 12% interest to benefits not paid within 60 days after satisfactory proof of loss even when the claim is reasonably in dispute.")],
 related=[("/research/sworn-proof-of-loss.html","Sworn proof of loss","The document that starts the clocks"),("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/underpaid-claim.html","Underpaid claim","Building a demand that holds up")],
 sources=[("DIFS: residential public adjuster contract FAQ","https://www.michigan.gov/difs/news-and-outreach/faq/insurance/residential-public-adj-contract"),("MCL 500.1226","https://law.justia.com/codes/michigan/chapter-500/statute-act-218-of-1956/division-218-1956-12/section-500-1226/"),("DIFS","https://www.michigan.gov/difs")],
),
"arizona": dict(
 name="Arizona", abbr="AZ", published="2026-12-01",
 title="Arizona Insurance Claim Help: 10- and 15-Working-Day Rules, Bad Faith, Suit Clauses",
 desc="Free Arizona insurance claim help: R20-6-801 claim deadlines, the Noble bad-faith tort, when short policy suit clauses are enforced, the 6-year contract period and DIFI complaints.",
 h1="Insurance claim help in Arizona",
 lead="Arizona sets firm working-day claim deadlines and recognizes a bad-faith tort. Arizona courts are also more skeptical than most of boilerplate suit deadlines in policies.",
 short="An Arizona insurer must <strong>acknowledge a claim within 10 working days</strong>, <strong>reply within 10 working days</strong>, finish investigating within <strong>30 days</strong> when reasonably possible, and <strong>accept or deny within 15 working days</strong> after proof of loss (A.A.C. R20-6-801). Arizona recognizes a first-party <strong>bad-faith tort</strong> (<em>Noble</em>, 1981). The written-contract period is <strong>6 years</strong>.",
 agency="Arizona Department of Insurance and Financial Institutions", phone="(602) 364-2499",
 complaint_url="https://difi.az.gov/file-complaint-against-insurance-entity",
 deadlines=[
  ("Acknowledge your claim","Within 10 working days of notice, unless it pays within that time.","A.A.C. R20-6-801(E)(1)"),
  ("Answer your communications","Within 10 working days when a reply is reasonably expected.","A.A.C. R20-6-801(E)(3)"),
  ("Finish investigating","Within 30 days of notice, unless it cannot reasonably be completed.","A.A.C. R20-6-801(F)"),
  ("Accept or deny","Within 15 working days after a properly executed proof of loss, or explain why more time is needed; then status letters every 45 days.","A.A.C. R20-6-801(G)(1)"),
  ("Your suit deadline","6 years on a written contract; a shorter policy clause may or may not be enforced.","A.R.S. 12-548; policy"),
 ],
 badfaith="""<p>Arizona recognizes a <strong>first-party bad-faith tort</strong> (<em>Noble v. National American Life</em>, 1981). The insurer acts in bad faith when it <strong>intentionally</strong> denies, fails to process or fails to pay a claim <strong>without a reasonable basis</strong>. Under <em>Zilisch v. State Farm</em> (2000), even a fairly debatable claim can support bad faith if the insurer did not investigate and evaluate it fairly. The claim-handling rules do not create their own lawsuit, but Arizona courts regularly admit them as evidence of the standard of care.</p>""",
 suit="""<p>Arizona's period for suits on a written contract is <strong>six years</strong> (A.R.S. 12-548). Many policies say one or two years. Arizona courts have <strong>refused to enforce boilerplate</strong> suit clauses unless the insurer shows it was <strong>prejudiced</strong> by the delay, but do not count on that. File within the policy's period when you can.</p>""",
 pa="""<p>Arizona licenses public adjusters through DIFI. Check the license before signing, and read the contract for the fee, what it is calculated on, and how to cancel.</p>""",
 extra=[("Is a one-year suit clause in an Arizona policy enforceable?","Not always. Arizona courts have declined to enforce boilerplate limitation clauses unless the insurer shows prejudice from the delay. The safest course is still to sue within the policy's period, or get an attorney's opinion before it runs.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/appraisal.html","Appraisal","Resolving a dispute over the amount")],
 sources=[("A.A.C. R20-6-801","https://www.law.cornell.edu/regulations/arizona/Ariz-Admin-Code-SS-R20-6-801"),("DIFI: where to get help","https://difi.az.gov/faq/where-can-consumers-turn-help-or-file-complaint"),("DIFI: file a complaint","https://azdfi.gov/consumers/help-problem/filing-complaint")],
),
"virginia": dict(
 name="Virginia", abbr="VA", published="2026-12-01",
 title="Virginia Insurance Claim Help: 15-Day Rules, Attorney's Fees, 2-Year Suit Rule",
 desc="Free Virginia insurance claim help: the 15-calendar-day claim rules, attorney's fees for bad-faith denials under Va. Code 38.2-209, the two-year standard-policy suit rule, public adjusters and Bureau of Insurance complaints.",
 h1="Insurance claim help in Virginia",
 lead="Virginia's claim rules run on 15-calendar-day clocks, and its bad-faith remedy is a fee-shifting statute. The two-year suit rule comes from the standard fire policy and is not tolled.",
 short="A Virginia insurer must <strong>acknowledge a claim within 15 calendar days</strong>, <strong>reply within 15 calendar days</strong>, and <strong>accept or deny within 15 calendar days</strong> after proof of loss (14VAC5-400). If it denies coverage or refuses to pay <strong>not in good faith</strong>, a court can award your <strong>costs and attorney's fees</strong> (Va. Code 38.2-209). Suit must start <strong>within two years</strong> after the loss (Va. Code 38.2-2105).",
 agency="Virginia State Corporation Commission, Bureau of Insurance", phone="(877) 310-6560",
 complaint_url="https://scc.virginia.gov/pages/Insurance",
 deadlines=[
  ("Acknowledge your claim","Within 15 calendar days of notice, unless it pays within that time.","14VAC5-400-50(A)"),
  ("Answer your communications","Within 15 calendar days when a reply is reasonably expected.","14VAC5-400-50(C)"),
  ("Accept or deny","Within 15 calendar days after receiving properly executed proof of loss, or explain why it needs more time.","14VAC5-400-60(B)"),
  ("Status updates","If the investigation is not complete, every 45 days.","14VAC5-400"),
  ("Your suit deadline","Within 2 years after the inception of the loss; no tolling provision.","Va. Code 38.2-2105"),
 ],
 badfaith="""<p>Virginia's main remedy is <strong>Va. Code 38.2-209</strong>: in a suit over first-party property coverage, the court may award your <strong>costs and reasonable attorney's fees</strong> if it finds the insurer, <strong>not acting in good faith</strong>, denied coverage or failed or refused to pay. Virginia courts have generally <strong>not</strong> recognized a separate tort for first-party bad faith, so the fee award is the main lever beyond the policy benefits.</p>""",
 suit="""<p>Every Virginia fire policy must include the standard provisions in <strong>Va. Code 38.2-2105</strong>, which bar suit unless it is <strong>commenced within two years next after inception of the loss</strong>. Courts have noted the statute has no tolling provision, so negotiations do not stop the clock. Calendar two years from the date of loss.</p>""",
 pa="""<p>Virginia licenses public adjusters and sets standards of conduct for them (Va. Code 38.2-1845.12). Verify the license with the Bureau of Insurance before signing, and read the fee and cancellation terms.</p>""",
 extra=[("Can I get my attorney's fees from a Virginia insurer?","Possibly. Va. Code 38.2-209 lets the court award costs and reasonable attorney's fees if it finds the insurer, not acting in good faith, denied coverage or refused to pay. It does not apply to an honest dispute.")],
 related=[("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/sworn-proof-of-loss.html","Sworn proof of loss","The document that starts the clocks")],
 sources=[("14VAC5-400-50","https://law.lis.virginia.gov/admincode/title14/agency5/chapter400/section50/"),("Va. Code 38.2-209","https://law.lis.virginia.gov/vacode/38.2-209"),("Va. Code 38.2-2105","https://law.lis.virginia.gov/vacode/title38.2/chapter21/section38.2-2105/"),("Bureau of Insurance contacts","https://appspre.scc.virginia.gov/boi/boi_contact.aspx")],
),
"kentucky": dict(
 name="Kentucky", abbr="KY", published="2026-12-01",
 title="Kentucky Insurance Claim Help: 30-Day Payment, 12% Interest, Suit Notices",
 desc="Free Kentucky insurance claim help: 15- and 30-day claim rules, 12% interest under KRS 304.12-235, the bad-faith tort, the insurer's duty to warn you before a suit deadline, the 2026 public adjuster law and complaints.",
 h1="Insurance claim help in Kentucky",
 lead="Kentucky adds 12% interest when an insurer does not try in good faith to settle within 30 days, and requires the insurer to warn you before a policy suit deadline runs out.",
 short="A Kentucky insurer must <strong>acknowledge a claim within 15 days</strong> and <strong>accept or deny within 30 days</strong> after proof of loss, or explain why it needs more time (806 KAR 12:095). Claims must be paid <strong>within 30 days</strong>; without a good-faith attempt to settle, the settlement bears <strong>12% interest</strong> (KRS 304.12-235). The insurer must give written notice <strong>at least 30 days before</strong> a policy suit deadline expires.",
 agency="Kentucky Department of Insurance", phone="(800) 595-6053",
 complaint_url="https://insurance.ky.gov/ppc/forms/complaints_home.aspx",
 deadlines=[
  ("Acknowledge your claim","Within 15 days of notice, unless it pays within that time.","806 KAR 12:095, sec. 5(1)"),
  ("Answer your communications","Within 15 days when a reply is reasonably expected.","806 KAR 12:095, sec. 5"),
  ("Accept or deny","Within 30 calendar days after proof of loss, or explain why more time is needed; updates every 45 days.","806 KAR 12:095, sec. 6"),
  ("Pay","Within 30 days of notice and proof of claim; 12% interest if the insurer did not try in good faith to settle.","KRS 304.12-235"),
  ("Warning before suit deadline","Written notice of the policy's limitation at least 30 days before it expires.","806 KAR 12:095"),
  ("Your suit deadline","Whatever the policy says, but not less than 1 year from when the cause of action accrues.","KRS 304.14-370"),
 ],
 badfaith="""<p>Kentucky recognizes first-party <strong>bad faith</strong> under the Unfair Claims Settlement Practices Act (KRS 304.12-230) and common law. Under <em>Wittmer v. Jones</em> (1993), you must show the insurer was obligated to pay, <strong>lacked a reasonable basis</strong> in law or fact for denying, and <strong>knew or recklessly disregarded</strong> that. Separately, <strong>KRS 304.12-235</strong> adds <strong>12% interest</strong> when the insurer fails to make a good-faith attempt to settle within 30 days, and <strong>attorney's fees</strong> when the delay was without reasonable foundation.</p>""",
 suit="""<p>Kentucky allows policies to shorten the suit period, but <strong>not to less than one year from when the cause of action accrues</strong> (KRS 304.14-370). Some courts have measured accrual from the insurer's denial rather than the date of loss. Kentucky also requires the insurer to give you <strong>written notice of the limitation at least 30 days before it runs</strong> (806 KAR 12:095). If you got no such notice, say so in writing.</p>""",
 pa="""<p>A 2026 Kentucky law reshaped public adjusting. Under KRS 304.9-4333 (effective July 15, 2026), fees are limited to a <strong>reasonable fee up to 10%</strong> of the settlement proceeds the fee can be based on. For <strong>two years beginning April 13, 2026</strong>, the state is <strong>not accepting new public adjuster license applications</strong> (KRS 304.9-430), so verify any adjuster's existing license with the Department before signing.</p>""",
 extra=[("My Kentucky policy says I have one year to sue. When does it start?","Kentucky law measures the minimum one-year period from when the cause of action accrues (KRS 304.14-370), which some courts have treated as the denial date. Your insurer must also warn you in writing at least 30 days before the limit runs.")],
 related=[("/research/bad-faith.html","Bad faith and claim handling","When handling crosses the line"),("/research/lawsuit-deadline.html","Insurance lawsuit deadlines","How policy deadlines are counted"),("/research/public-adjuster-vs-attorney.html","Public adjuster vs. attorney","Who to hire, and when")],
 sources=[("806 KAR 12:095","https://apps.legislature.ky.gov/law/kar/titles/806/012/095/"),("KRS 304.12-235","https://codes.findlaw.com/ky/title-xxv-business-and-financial-institutions/ky-rev-st-sect-304-12-235.html"),("KRS 304.9-4333 (public adjuster fees)","https://apps.legislature.ky.gov/law/statutes/statute.aspx?id=57845"),("KRS 304.9-430","https://apps.legislature.ky.gov/law/statutes/statute.aspx?id=56893")],
),
}

NO_PA = {'alabama':'an Alabama attorney','arkansas':'an Arkansas attorney','kansas':'a Kansas attorney'}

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
      (f"Can I get free help with an insurance claim in {n}?", f"Yes. The {s['agency']} helps with complaints at no cost, legal aid organizations in {n} take some insurance cases, and our free guides help you organize the claim yourself."),
    ] + s["extra"]
    ld = {"@context":"https://schema.org","@graph":[
      {"@type":"Article","@id":url+"#article","headline":s["h1"],"description":s["desc"],"url":url,
       "datePublished":s.get("published","2026-11-30"),"dateModified":TODAY,"inLanguage":"en-US",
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

<div class="cta"><strong>Need a real person?</strong>
<p>Get a written repair estimate from a former licensed general contractor with 12+ years in construction and renovation. Flat fee, quoted up front. The estimate is yours to submit to your insurer.</p>
<a class="btn" href="sms:+17273367430?body=Repair%20estimate%20request" data-funnel-step="estimate-request" data-product="estimate" data-channel="text">Text 727-336-7430</a> &nbsp; <a class="btn" href="mailto:support@yprivateai.com?subject=Repair%20estimate%20request" data-funnel-step="estimate-request" data-product="estimate" data-channel="email">Email us</a>
<p style="font-size:13px;color:var(--dim);margin:14px 0 0">We don't adjust or negotiate claims. For negotiation help, contact {NO_PA.get(slug,'a licensed public adjuster or attorney in your state')}.</p></div>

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
