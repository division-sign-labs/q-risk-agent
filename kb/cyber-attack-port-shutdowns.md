# Cyber-attacks disrupt global supply chains: published forecast

Question: Will a single cyber-attack shut down five or more major container ports before January 1, 2028?
Published forecast: 4% (as of 2026-12-02T18:38:34+00:00). Resolves by 2028-01-01T00:00:00+00:00.
Previous forecast: 4.3% (as of 2026-11-28T22:18:22+00:00).

## Reasoning
We put the probability at 4% because only one past attack, NotPetya in 2017, hit terminals at this many major ports. The 2026 attacks at Tanjung Pelepas and Santos either stopped one terminal for hours or left terminal operations untouched.

## Resolution rules
Resolves YES if a single cyber-attack with onset on or after November 28, 2026 shuts down five or more major container ports before January 1, 2028 (00:00 UTC).
A major container port is a port in the Lloyd's List top-100 ranking. A port is shut down when a container terminal at the port suspends vessel operations for 48 hours or more. A port on manual fallback is not shut down.
A single attack means the same vendor, platform or exploited vulnerability, with onset inside seven days. The operator, the port authority, the vendor or a national cyber agency must attribute the suspension to a cyber-attack, and IMF PortWatch daily port calls confirm its length.
Resolves NO otherwise. Attacks with onset before November 28, 2026 do not count.

## Key drivers
- **Shared networks across terminals of one operator group** (pushes the forecast up). When terminals at many ports share one operator's corporate network, a single intrusion can halt all of them at once, while separately run terminal systems confine damage to one site. Current reading: As of Nov 28, 2026, Santos's 53 terminals each ran their own operating systems, keeping cargo handling outside the port authority attack; confined incidents lower the probability of YES.
- **Extortion and ransomware targeting of the port sector** (pushes the forecast up). More ransomware and extortion campaigns aimed at ports and terminals raise the probability that one campaign reaches several terminals before defenders react. Current reading: None
- **State-linked destructive malware activity** (pushes the forecast up). Destructive malware released in a geopolitical conflict can spread through shared networks without regard to target and wipe systems, which makes outages longer and wider than extortion attacks. Current reading: None
- **Length of terminal outages after cyber incidents** (pushes the forecast up). The rules require 48 hours or more of suspended vessel operations without manual fallback, so faster restarts or manual workarounds keep affected ports from counting. Current reading: None
- **Public attribution of outages to cyber-attacks** (pushes the forecast up). An outage counts only when the operator, port authority, vendor or a national cyber agency attributes it to a cyber-attack, so unattributed information technology failures do not count. Current reading: None
- **Exposure of terminal operating system software** (pushes the forecast up). Stolen deployment data and exploitable flaws in widely used terminal operating system software let one actor reach many terminals through the same vendor or vulnerability. Current reading: None
- **Duration of terminal system outages** (pushes the forecast up). Longer restoration of terminal and port systems after an attack makes the loss larger through more days of halted cargo, idle vessels and rerouting, while fast restarts keep it smaller. Current reading: None
- **Manual fallback at terminals** (pushes the forecast down). Terminals that can keep cranes, gates and berthing running on manual procedures make the loss smaller, while terminals with no workable fallback make it larger. Current reading: None
- **Throughput of ports affected** (pushes the forecast up). An attack that halts the largest container hubs makes the loss larger because more cargo value, shipping lines and shippers are delayed per day than at smaller ports. Current reading: None
- **Destructive rather than extortion malware** (pushes the forecast up). Wiper malware that destroys systems across a whole operator group makes the loss larger through rebuild costs and longer outages than ransomware that can be decrypted or contained. Current reading: None
- **War and state-attack exclusions** (pushes the forecast down). When the attack is attributed to a state and policies carry war or state-backed cyber exclusions, insurers deny more claims, which makes the insured part smaller. Current reading: None
- **Affirmative cyber cover purchased** (pushes the forecast up). More port operators, shipping lines and cargo owners holding affirmative cyber policies with business interruption cover makes the insured part larger, while reliance on silent cover in property policies makes it smaller. Current reading: None
- **Waiting periods versus outage length** (pushes the forecast up). Outages shorter than the business interruption waiting period in cyber policies leave most losses uninsured, so short outages make the insured part smaller and long outages make it larger. Current reading: None

## Scenarios
- **No attack shuts down any major port** (resolves no, 78% of outcomes). No single qualifying cyber-attack causes a top-100 port container terminal to suspend vessel operations for 48 hours or more with attribution and IMF PortWatch confirmation before Jan 1, 2028.
- **Largest attack shuts down 1 to 2 major ports** (resolves no, 15.5% of outcomes). The largest single qualifying cyber-attack shuts down one or two top-100 ports for 48 hours or more.
- **Largest attack shuts down 3 to 4 major ports** (resolves no, 2.5% of outcomes). The largest single qualifying cyber-attack shuts down three or four top-100 ports for 48 hours or more.
- **Compromise of one multi-port terminal operator's network** (resolves yes, 2.2% of outcomes). The attack enters the corporate or shared information technology network of a single terminal operator group that runs terminals at five or more top-100 ports, and the group's terminals stop vessel operations for 48 hours or more. The 2017 NotPetya outage at APM Terminals and the 2023 DP World Australia outage followed this pattern.
- **Compromise of a shared terminal software vendor or platform** (resolves yes, 1% of outcomes). The attack compromises a terminal operating system vendor, a software update channel or a shared hosted platform used by several unrelated terminal operators, and terminals at five or more top-100 ports suspend vessel operations for 48 hours or more.
- **Mass exploitation of one vulnerability across independent operators** (resolves yes, 0.5% of outcomes). One threat actor or self-spreading malware exploits the same vulnerability in separate networks of unrelated operators within seven days, with no shared vendor compromise, and terminals at five or more top-100 ports suspend vessel operations for 48 hours or more.
- **Another route** (resolves yes, 0.3% of outcomes). Holds every qualifying event that passes none of the route tests. Examples: an attack on a shared national port community system that forces terminals in several ports to stop vessel operations; an attack on a navigation or vessel traffic service platform that halts berthing at five or more ports.

## Sub-questions
- Will a container terminal at a Lloyd's List top-100 port suspend vessel operations for 48 hours or more because of a cyber-attack by Jun 30, 2027? Chance: 11%. Headline forecast if Yes: 16.1%; if No: 2.5%.
- Will one cyber-attack disrupt container terminal operations in at least two countries by Jun 30, 2027? Chance: 9%. Headline forecast if Yes: 14%; if No: 3%.
- Will a terminal operating system vendor disclose a cyber incident affecting customer terminals by Jun 30, 2027? Chance: 10%. Headline forecast if Yes: 10.8%; if No: 3.2%.
- Will China invade Taiwan by December 31, 2027? Chance: 8.5%. Headline forecast if Yes: 8.7%; if No: 3.6%.
- Will a national cyber agency issue an advisory on a vulnerability or threat actor targeting port terminal operating systems by Jun 30, 2027? Chance: 30%. Headline forecast if Yes: 4.8%; if No: 3.6%.
- Will the October 2026 information technology failure at the TIL MSC terminals in Le Havre be attributed to a cyber-attack by Mar 31, 2027? Chance: 13%. Headline forecast if Yes: 3.1%; if No: 4.1%.
- EU country blames Russia for new sabotage attack by January 31, 2027? Chance: 83.5%. Headline forecast if Yes: None; if No: None.

## Insurance products this risk touches
- **Ports and terminals**: Port liability, equipment, lost income and port blockage with no damage at the site.
- **Marine cargo**: Loss of or damage to goods in transit by sea; delay, war and strikes excluded.
- **Supply chain interruption**: Income lost when a supplier or another firm the business relies on is disrupted.
- **Cyber**: Costs of a cyber or privacy breach; lost income from a network attack or failure, also at a provider.
- **Trade disruption**: Lost income and extra cost from a block on trade, with no damage to own property.

## Share of the forecast's average loss, by product
- Cyber: 55%. Pays for: Incident response, system restoration, extortion costs and lost income of terminal operators, port authorities and carriers from the network outage.
- Tech E&O: 9.7%. Pays for: Liability of the terminal software or platform vendor to its port customers for the failure of its product or service.
- Ports and terminals: 8.3%. Pays for: Lost income and liability of terminal operators and port authorities while vessel operations are suspended, where cyber cover is not excluded.
- Other lines: 8%.
- Supply chain interruption: 7.7%. Pays for: Income lost by shippers and manufacturers when the ports they depend on stop handling their containers, where policy wording allows non-damage triggers.
- Trade disruption: 4.3%. Pays for: Lost income and extra shipping and rerouting costs for traders whose goods are blocked at the closed ports.
- D&O: 4%. Pays for: Defense and settlement of shareholder or regulator actions against directors of the vendor or operators after the attack.
- Loss of hire: 3%. Pays for: Daily income lost by shipowners whose vessels are held waiting at blocked ports, where the policy covers port blockage.

## Companies named in the forecast
- **APM Terminals** (terminal operator). NotPetya stopped gate, crane and booking operations at 17 of its 76 terminals in June 2017, including Rotterdam and Los Angeles-Long Beach.
- **Maersk** (container carrier). Its information systems were disabled by the Petya malware on Jun 27, 2017, delaying cargoes and spreading the outage to its terminal network.
- **N0n** (threat actor). The extortion group posted 38 port, terminal, shipping and logistics organizations on Oct 12, 2026, claiming theft of terminal operating system data.
- **DP World** (terminal operator). A cyberattack on Nov 10, 2023 forced it to take four Australian container terminals offline until Nov 13, 2023.
- **Santos Port Authority** (port authority). Its systems were hit on Nov 6, 2026 and only 40% were restored after 20 days, while vessel berthings and cargo handling continued.
- **Santos Brasil** (terminal operator). N0n claimed to have stolen its terminal operating system database scripts and published files after non-payment. The company had not confirmed a breach.
- **Pusan Newport Company** (terminal operator). N0n listed it on Oct 12, 2026, claiming theft of terminal operating system deployment data and demanding $12 million. No shutdown was reported.
- **TIL MSC** (terminal operator). A major information technology malfunction paralyzed both of its Le Havre container terminals from Oct 14, 2026, but no cyberattack was confirmed.
- **Port System Authority of the Northern Tyrrhenian Sea** (port authority). A cyberattack on Nov 29, 2026 crashed its computer systems and forced emergency gate procedures.
- **Port of Tanjung Pelepas** (attacked port operator). A cyberattack hit its container terminal operating systems and halted terminal operations for several hours, followed by a phased restart.

## Dated evidence
- 2026-11-29: More than 20 days after the 6 November 2026 cyberattack, the Santos Port Authority had restored only 40% of its systems. (raises the forecast; source: https://timesbrasil.com.br/brasil/porto-santos-recupera-sistemas-ataque-hacker/)
- 2026-11-29: A cyberattack hit the Port System Authority of the Northern Tyrrhenian Sea's computer systems on 29 November 2026, locking and crashing them and forcing temporary disconnection of the GTS3 access-control system with emergency gate procedures. (raises the forecast; source: https://www.worldports.org/attacco-hacker-alla-port-authority-di-livorno/)
- 2026-11-28: Santos has 53 leased or privately owned terminals that each run their own operating systems, which kept terminal cargo handling outside the blast radius of the port authority's cyberattack. (lowers the forecast; source: https://vessels.news/articles/santos-ran-gates-by-hand-for-18-days-after-cyber-attack)
- 2026-11-24: The Santos Port Authority restored its Customer and Supplier Portal and intranet on 24 November 2026, 18 days after the cyberattack, while vessel berthings and cargo handling were never disrupted. (lowers the forecast; source: https://vessels.news/articles/santos-ran-gates-by-hand-for-18-days-after-cyber-attack)
- 2026-11-23: Santos restored core functions of its Supervia vessel-planning platform on 23 November 2026, but as of 30 November 2026 it still could not publish vessel movement data on its website. (context; source: https://www.worldports.org/port-of-santos-unable-to-recover-its-systems-after-cyberattack/)
- 2026-11-19: On 19 November 2026, 13 days after the Santos incident began, the port authority was still using manual access records while restoring its systems. (lowers the forecast; source: https://www.infomarine.net/en/technology/35-cyber-security/94301-cyberattack-disrupts-port-of-santos-it-systems-for-nearly-two-weeks.html)
- 2026-11-06: The Santos Port Authority confirmed a cyberattack on Nov 10, 2026 after its systems were partially unavailable since Nov 6, 2026, but terminal operators said the incident was confined to the port authority and did not affect operations or risk shutdown. (lowers the forecast; source: https://www1.folha.uol.com.br/internacional/en/business/2026/11/port-of-santos-confirms-cyberattack-says-it-does-not-know-whether-data-was-accessed-without-authorization.shtml)
- 2026-10-30: Lloyd's List's 2026 ranking lists Shanghai as the busiest container port with 55.1 million TEU, Singapore second with 44.7 million TEU, and Rotterdam twelfth with 14.2 million TEU. (context; source: https://seasiastats.com/statistic/15-busiest-container-ports-in-the-world-in-2026-qRij6)
- 2026-10-14: Since Oct 14, 2026 a major IT malfunction paralyzed both TIL MSC container terminals at Le Havre, preventing any container from entering or leaving, though a cyberattack was not confirmed. (lowers the forecast; source: https://lemarin.ouest-france.fr/shipping/bug-informatique-ou-cyberattaque-les-terminaux-de-til-msc-au-havre-fortement-perturbes-9e094700-c9fe-11f1-ad87-e24a1a2986e9)
- 2026-10-12: On Oct 12, 2026 the N0n extortion group posted 38 port, terminal, shipping and logistics organizations in 18 countries, but no victim publicly confirmed a breach and no N0n malware was found. (raises the forecast; source: https://threatroundup.com/news/n0n-extortion-group-38-shipping-firms-cyfirma/)
- 2026-10-12: N0n listed South Korea's Pusan Newport Company on Oct 12, 2026, claiming exfiltration of terminal operating system deployment data and demanding $12 million, without a reported shutdown. (raises the forecast; source: https://siberpol.com/pusan-newport-company-listed-by-n0n-ransomware-group)
- 2026-10-12: On Oct 12, 2026 N0n claimed to have compromised Santos Brasil and exfiltrated terminal operating system database scripts, then published files on Oct 19, 2026 after non-payment; Santos Brasil had not confirmed the breach. (raises the forecast; source: https://qpulse.quasarcybertech.com/news/6661/ransomware-group-n0n-claims-exfiltration-of-santos-brasil-port-terminal-operational-data)
- 2026-09-09: A cybersecurity incident at Malaysia's Port of Tanjung Pelepas temporarily halted container terminal operations, and a phased restart began on Sep 10, 2026. (lowers the forecast; source: https://www.lloydslist.com/LL1158420/Cyber-attack-disrupts-operations-at-Malaysia%E2%80%99s-Port-of-Tanjung-Pelepas)
- 2026-09-09: A cyberattack hit Tanjung Pelepas container terminal operating systems at 23:34 local time on Sep 9, 2026, causing a shutdown that lasted several hours. (lowers the forecast; source: https://www.trasportoeuropa.it/english/cyber-attack-disrupts-operations-at-tanjung-pelepas-port/)
- 2023-11-10: A cyberattack on Nov 10, 2023 forced DP World to take its four Australian container terminals in Melbourne, Sydney, Brisbane and Perth offline, with operations resuming on Nov 13, 2023. (raises the forecast; source: https://container-news.com/dp-worlds-australian-terminals-restore-activities-after-cyber-attack/)
- 2017-06-28: Maersk said on Jun 28, 2017 that its computer systems were hit by the global Petya cyberattack, causing problems processing orders and delaying cargoes. (raises the forecast; source: https://www.reuters.com/article/world/cyber-attack-hits-shipper-maersk-causes-cargo-delays-idUSKBN19J0Q8/)
- 2017-06-27: Dutch broadcaster RTV reported that 17 shipping container terminals run by APM Terminals were hacked, including two in Rotterdam and 15 elsewhere. (raises the forecast; source: https://www.reuters.com/article/technology/cyberattack-hits-17-apm-shipping-container-terminals-dutch-broadcaster-rtv-idUSKBN19I1WY/)
- 2017-06-27: NotPetya malware disabled Maersk's information systems on Jun 27, 2017 and stopped gate, crane and booking operations at APM Terminals, with 17 of the operator's 76 terminals affected and closures reported at Los Angeles-Long Beach, New York-New Jersey, Rotterdam and Mumbai-Jawaharlal Nehru. (raises the forecast; source: https://worldfreightmonitor.com/events/2017/notpetya-cyberattack-maersk-2017/)
- 2017-06-27: India's Jawaharlal Nehru Port Trust reported that the June 2017 global cyberattack shut down only the APM Maersk-operated GTI terminal while the other three container terminals at the port worked at full efficiency. (lowers the forecast; source: https://www.pib.gov.in/PressReleasePage.aspx?PRID=1494047)

## Supporting forecasts
### CISA KEV count
Will CISA add at least 20 vulnerabilities to the KEV catalog in Nov 2026? Published forecast 99% (as of 2026-11-27T07:39:40+00:00). YES requires at least 20 entries with a November Date Added in the Known Exploited Vulnerabilities (KEV) catalog at the Dec 1, 2026 check. Forecasters cite 16 additions through Nov 17, 2026 and 10 on Nov 25, 2026, already above 20; only rare removals or re-dating could reverse this.
- Driver: **Pace of KEV additions** (pushes the forecast up). Each new CVE CISA adds with a November Date Added raises the count toward and past the threshold.
- Driver: **Catalog removals or Date Added revisions** (pushes the forecast down). If CISA deletes or re-dates entries, November-dated entries visible at resolution could fall below 20.
- Driver: **Display fidelity of the resolution source** (pushes the forecast up). The market resolves only on Date Added values visibly displayed at cisa.gov, so an accurate and accessible display confirms the count.
- Sub-question: As of 23:59 ET on Nov 30, 2026, does the CISA KEV catalog show at least 20 entries with a Date Added between Nov 1 and Nov 30, 2026? Chance: 98%.
- Sub-question: Will the cisa.gov Known Exploited Vulnerabilities Catalog page be accessible and display Date Added values at 10:00 AM ET on Dec 1, 2026? Chance: 95%.
- Sub-question: Will the KEV catalog show at least 40 entries with a Date Added in November 2026 as of Nov 30, 2026? Chance: 76%.
- Sub-question: Will CISA remove from the KEV catalog, or change the Date Added of, any entry originally dated Nov 1-30, 2026 before Dec 1, 2026? Chance: 9%.
- Sub-question: Will CISA add at least one vulnerability to the KEV catalog with a Date Added between Nov 26 and Nov 30, 2026? Chance: 91%.
- Sub-question: Will CISA issue a new emergency directive between Nov 27 and Nov 30, 2026? Chance: 4%.
- 2026-11-25: CISA added 10 new vulnerabilities to the KEV Catalog on 2026-11-25. (source: https://www.cisa.gov/news-events/alerts/2026/11/25/cisa-adds-10-known-exploited-vulnerabilities-catalog)
- 2026-11-24: CISA added three new vulnerabilities to the KEV Catalog on 2026-11-24. (source: https://www.cisa.gov/news-events/alerts/2026/11/24/cisa-adds-three-known-exploited-vulnerabilities-catalog)
- 2026-11-23: CISA added two new vulnerabilities to the KEV Catalog on 2026-11-23. (source: https://www.cisa.gov/news-events/alerts/2026/11/23/cisa-adds-two-known-exploited-vulnerabilities-catalog)
- 2026-11-20: CISA added four new vulnerabilities to the KEV Catalog on 2026-11-20. (source: https://www.cisa.gov/news-events/alerts/2026/11/20/cisa-adds-four-known-exploited-vulnerabilities-catalog)
- 2026-11-20: In the window from 2026-11-18 to 2026-11-20, CISA added 8 vulnerabilities to the KEV Catalog. (source: https://gociux.com/insights/kev-digest-2026-11-20)
- 2026-11-20: A weekly KEV review published on 2026-11-24 counted nine vulnerabilities added between 2026-11-16 and 2026-11-20. (source: https://cyber-threat.net/weekly-kev-changes-2026-11-23/)
- 2026-11-18: CISA added four new vulnerabilities to the KEV Catalog on 2026-11-18. (source: https://www.cisa.gov/news-events/alerts/2026/11/18/cisa-adds-four-known-exploited-vulnerabilities-catalog)
- 2026-11-17: Between 2026-11-03 and 2026-11-17, CISA added 16 vulnerabilities to the KEV Catalog. (source: https://theterminal.space/security/cisa-kev-november-three-day-triage-vs-14-day)
- 2026-11-13: A KEV monthly tracker snapshot fetched on 2026-11-13 counted 13 catalog additions in November 2026 so far. (source: https://defend.network/research/kev-monthly.html)
- 2026-11-10: CISA added six new vulnerabilities to the KEV Catalog on 2026-11-10. (source: https://www.cisa.gov/news-events/alerts/2026/11/10/cisa-adds-six-known-exploited-vulnerabilities-catalog)
- 2026-11-10: The KEV JSON feed version 2026.11.10 contained 1,779 entries and its last dateAdded was 2026-11-10. (source: https://keensafe.com/resources/blog/kev-exploitation-timelines-analysis)
- 2026-11-09: CISA's KEV catalog held 1,773 entries on 2026-11-09, with 289 additions in 2026 up to that date. (source: https://www.hackthehammer.com/known-exploited-vulnerabilities-statistics/)
- 2026-11-06: The KEV catalog contained 1,768 entries as of November 6, 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA had added 284 vulnerabilities to the KEV catalog during 2026 through November 6. (source: www.immunitysec.com)
- 2026-11-06: The in-progress November 2026 KEV count was 2 as of the tracker’s November 6, 2026 update, below the question’s threshold of 20. (source: www.immunitysec.com)
- 2026-11-06: CISA added 18 vulnerabilities to the KEV catalog in November 2023. (source: www.immunitysec.com)
- 2026-11-06: CISA added 43 vulnerabilities to the KEV catalog in September 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA added 23 vulnerabilities to the KEV catalog in June 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA added 17 vulnerabilities to the KEV catalog in January 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA added 31 vulnerabilities to the KEV catalog in August 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA added 31 vulnerabilities to the KEV catalog in April 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA added 28 vulnerabilities to the KEV catalog in February 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA added 26 vulnerabilities to the KEV catalog in July 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA added 11 vulnerabilities to the KEV catalog in November 2025. (source: www.immunitysec.com)
- 2026-11-06: CISA added 22 vulnerabilities to the KEV catalog in November 2024. (source: www.immunitysec.com)
- 2026-11-06: CISA added 21 vulnerabilities to the KEV catalog in May 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA added 26 vulnerabilities to the KEV catalog in March 2026. (source: www.immunitysec.com)
- 2026-11-06: CISA added 36 vulnerabilities to the KEV catalog in October 2026. (source: www.immunitysec.com)
- 2026-11-05: Between October 26 and November 4, 2026, CISA added 12 vulnerabilities from 10 vendors to the KEV catalog. (source: vulnerabilities.cyfenced.com)
- 2026-11-04: CISA said it will continue adding vulnerabilities that satisfy its criteria, without specifying a number or timetable. (source: www.cisa.gov)
- 2026-11-04: Potential KEV additions must have a CVE ID, evidence of exploitation, and clear mitigation guidance. (source: www.cisa.gov)
- 2026-11-04: CVE-2024-27834 had a displayed KEV Date Added of November 4, 2026. (source: www.cisa.gov)
- 2026-11-04: CISA added 10 vulnerabilities to the KEV catalog in November 2022. (source: hard.fyi)
- 2026-11-03: CVE-2026-119977 had a displayed KEV Date Added of November 3, 2026. (source: www.cisa.gov)
- n/a: CISA maintains the KEV catalog as an authoritative source of vulnerabilities exploited in the wild. (source: www.cisa.gov)
### Hormuz transits
Will the 7-day moving average of transit calls through the Strait of Hormuz be above 60 before January 1, 2028? Published forecast 33.3% (as of 2026-11-27T07:39:41+00:00). We put the probability at 33% because the PortWatch average has mostly stayed in single digits since March 2026, and it peaked at 31.86 on June 29, 2026 before that month's framework collapsed. A new US–Iran framework reported Nov 27, 2026 still lacks Trump's approval.
- Driver: **US-Iran political agreement / ceasefire** (pushes the forecast up). A signed and implemented reopening deal or effective ceasefire removes Iran's stated precondition for reopening and allows shipowners to resume transits.
- Driver: **Iranian military enforcement and attacks on shipping** (pushes the forecast down). Strikes, mines and IRGC orders to keep the strait closed deter transits and keep the threat level SEVERE.
- Driver: **Commercial traffic momentum and insurer confidence** (pushes the forecast up). Rising non-Iranian transits and restored war-risk cover build traffic toward the threshold. Stalled momentum keeps averages in single digits.
- Driver: **AIS visibility of transits** (pushes the forecast up). Dark convoy passages and AIS gaps hide real traffic from the PortWatch series. Wider AIS use as risk falls raises the measured count toward true traffic.
- Driver: **US-facilitated escort operations** (pushes the forecast up). US-escorted convoys add transits independently of any Iranian agreement, though they may sail dark.
- Sub-question: Will the 7-day moving average of transit calls through the Strait of Hormuz be above 60 before October 1, 2027? Chance: 27%.
- Sub-question: Will the 7-day moving average of transit calls through the Strait of Hormuz be above 60 before July 1, 2027? Chance: 19.5%.
- Sub-question: US announces end of Iranian blockade by March 31, 2027? Chance: 50.5%.
- Sub-question: Will the 7-day moving average of transit calls through the Strait of Hormuz be above 60 before April 1, 2027? Chance: 12%.
- Sub-question: Will the IMF PortWatch 7-day moving average of Strait of Hormuz transit calls exceed 30 at any point between December 1, 2026 and March 31, 2027? Chance: 36%.
- Sub-question: Will JMIC lower its Strait of Hormuz threat assessment below SEVERE at any point before April 1, 2027? Chance: 13%.
- Sub-question: US-Iran Hormuz Agreement by December 31, 2026? Chance: 11.5%.
- Sub-question: US x Iran Effective Ceasefire by December 31? Chance: 85.5%.
- 2026-11-27: As of 27 November 2026, a rolling seven-day average of Strait of Hormuz crossings stood at 6.1 a day, about 7% of the pre-crisis normal of 84.8 a day. (source: https://theoceanculture.com/how-many-ships-through-hormuz-today/)
- 2026-11-27: On 27 November 2026, reports said the United States and Iran had reached a tentative framework for a 60-day memorandum of understanding aimed at reopening the Strait of Hormuz, but President Donald Trump had not yet signed off. (source: https://ilkha.com/english/world/us-and-iran-reach-tentative-deal-to-reopen-strait-of-hormuz-and-resume-nuclear-talks-536146)
- 2026-11-26: On 26 November 2026, Iran's Revolutionary Guards spokesman Hossein Mohebbi said the force was using heavy firepower to keep the Strait of Hormuz closed. (source: https://www.forwardernews.com/news/2026-11-26-iran-keeps-hormuz-shut)
- 2026-11-26: On 26 November 2026, Iranian Foreign Minister Abbas Araghchi said Iran's demands must be met and implemented before the Strait of Hormuz is reopened. (source: https://www.israelnationalnews.com/news/437249)
- 2026-11-24: Six vessels transited the Strait of Hormuz on 24 November 2026, about 7% of the pre-crisis norm of roughly 88 per day. (source: https://thehormuzstrait.com/strait-of-hormuz-sitrep-25-nov-2026/)
- 2026-11-23: On 23 November 2026, Iran's army commander-in-chief Major General Amir Hatami ordered his navy to close the Strait of Hormuz further day by day until Washington met Tehran's conditions. (source: https://www.euronews.com/2026/11/24/iran-orders-hormuz-closed-further-day-by-day-as-qatar-seeks-to-revive-peace-talks)
- 2026-11-22: IMF PortWatch recorded 1 ship transit through the Strait of Hormuz on 22 November 2026, with a seven-day average of 2.7 ships a day and a thirty-day average of 3.2. (source: https://globaloilshock.com/en/data/strait-of-hormuz-ship-transits/)
- 2026-11-21: JMIC cited 114 U.S.-facilitated crossings through the Strait of Hormuz from 19 to 21 November 2026. (source: https://ishormuzopen.info/)
- 2026-11-19: According to Vortexa data, the seven-day moving average of crossings by vessels carrying crude oil, fuel and LNG through the Strait of Hormuz stood above 26 vessels in the period up to 19 November 2026. (source: https://www.worldports.org/tanker-traffic-increases-in-the-strait-of-hormuz/)
- 2026-11-12: As of 12 November 2026, JMIC continued to assess the Strait of Hormuz as SEVERE, meaning deliberate hostile action was considered highly likely. (source: https://www.swedishclub.com/news/member-alert/persian-gulf-and-strait-of-hormuz-operational-update-2/)
- 2026-11-08: IMF PortWatch's AIS-based series extended to 8 November 2026 showed 27 transit calls for 2 to 8 November, under four a day. (source: https://valuechainasia.com/articles/logistics/hormuz-transits-ais-ukmto-portwatch)
- 2026-11-01: IMF PortWatch's seven-day average was 4.4 transit calls a day on 1 November 2026 and had last been at or above 60 on 2 March 2026. (source: https://aureum-eo.ai/prediction-markets/strait-of-hormuz)
- 2026-10-31: In October 2026, the Strait of Hormuz averaged 3.8 transits a day, of which 0.7 were tankers, according to IMF PortWatch. (source: https://globaloilshock.com/en/data/strait-of-hormuz-ship-transits/)
- 2026-10-22: Tehran said seven oil tankers caught fire or were damaged in the Strait of Hormuz overnight on October 21-22, 2026 after being hit by Iran or striking naval mines. (source: www.washingtonpost.com)
- 2026-10-22: IMF PortWatch data through October 18, 2026 showed a seven-day average of 3.7 Strait of Hormuz crossings, far below the question's above-60 threshold. (source: ishormuzopen.info)
- 2026-10-22: IMF PortWatch's highest daily Strait of Hormuz count in the 90 days through October 18, 2026 was 10 crossings on August 8. (source: ishormuzopen.info)
- 2026-10-22: PortWatch cautions that its published AIS-derived crossing series may lag and be revised. (source: ishormuzopen.info)
- 2026-10-22: Fitch expected a durable agreement to reopen the Strait of Hormuz in early 2027. (source: straits.live)
- 2026-10-22: Iranian parliament speaker Mohammad Bagher Ghalibaf said on October 4, 2026 that the Strait of Hormuz would not open until Iran's seven conditions were met. (source: straits.live)
- 2026-10-22: A June 17, 2026 US-Iran framework intended to reopen the Strait of Hormuz toll-free for 60 days failed to produce a lasting reopening after the ceasefire frayed within days. (source: straits.live)
- 2026-10-20: IndustryWeek assessed the Strait of Hormuz as severely constrained on October 19, 2026, with commercial-vessel attacks continuing at an elevated rate. (source: www.industryweek.com)
- 2026-10-20: UKMTO recorded 10 attacks in the Strait of Hormuz during the seven days preceding its October 16, 2026 weekly report. (source: www.industryweek.com)
- 2026-10-20: A container ship struck by an unidentified projectile on October 13, 2026 caught fire, drifted and sank the following day, according to UKMTO. (source: www.industryweek.com)
- 2026-10-20: President Donald Trump publicly rejected on September 26, 2026 an Iranian proposal to reopen the Strait of Hormuz and end fighting within seven days. (source: www.industryweek.com)
- 2026-10-16: BBC Verify found that 12 vessels were attacked between October 5 and October 11, 2026, the largest weekly number reported to UKMTO since the war began. (source: www.bbc.com)
- 2026-10-15: Iranian army spokesperson Mohammad Akraminia said on October 16, 2026 that Iran would reopen the Strait of Hormuz if the United States left the region. (source: www.bbc.com)
- 2026-10-13: The International Monetary Fund expected the Strait of Hormuz to be fully open to shipping by March 2027. (source: jarayid.com)
- 2026-10-13: The International Monetary Fund expected Strait of Hormuz shipping to return to pre-war levels by October 2027, before the resolution deadline. (source: jarayid.com)
- 2026-10-12: Non-Iranian-linked westbound Hormuz transits rose to at least 231 in September 2026 from 198 in August and 160 in July. (source: www.lloydslistintelligence.com)
- 2026-10-12: At least 477 non-Iranian-linked Hormuz transits were tracked in September 2026, the highest monthly number since the war began at the end of February. (source: www.lloydslistintelligence.com)
- 2026-10-12: Lloyd's List Intelligence counted 124 non-Iranian-linked Hormuz transits from September 21 through September 27, 2026, while its methodology covers cargo-carrying vessels over 10,000 deadweight tonnes rather than the PortWatch AIS series. (source: www.lloydslistintelligence.com)
- 2026-10-07: Kpler assessed that full reopening of the Strait of Hormuz should not be expected within the six months following October 1, 2026, but projected an extended recovery through 2027. (source: www.kpler.com)
- 2026-10-07: Kpler observed that Hormuz transits had risen despite persistent hostilities by October 1, 2026. (source: www.kpler.com)
- 2026-10-07: Kpler shifted its base case on October 1, 2026 toward slower, uneven Strait of Hormuz normalization under continued conflict rather than reopening triggered by a comprehensive political agreement. (source: www.kpler.com)
- 2026-10-07: Windward assessed that 52% of September 2026 Hormuz transits were dark convoy passages, while AIS- and satellite-visible transits averaged 13 per day. (source: windward.ai)
- 2026-10-06: PortWatch weekly averages remained between 1 and 6 transits per day in 24 of the 30 weeks from March 2 through September 27, 2026. (source: monacotradeforum.com)
- 2026-10-06: PortWatch's highest single-day Strait of Hormuz count after March 2, 2026 was 51 on June 24. (source: monacotradeforum.com)
- 2026-10-06: The highest PortWatch weekly average after the March traffic collapse was 30.4 daily transits in the week beginning June 22, 2026, still below the question's above-60 threshold. (source: monacotradeforum.com)
- 2026-10-02: IMF PortWatch's seven-day moving average peaked at 31.86 on June 29, 2026 during the period beginning May 11, 2026. (source: www.xt.com)
- 2026-03-22: The PortWatch average from March 2 through March 22, 2026 was 4.5 transit calls per day. (source: antistatic.exchange)

## What the forecast does not contain
No premiums, rates or prices; no claims data, recovery times or loss benchmarks; no customer or portfolio information.
