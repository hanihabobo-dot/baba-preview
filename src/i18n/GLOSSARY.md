# Arabic and Turkish versions: rules and glossary

The English copy in `src/content/` is the approved text. `src/i18n/<lang>/content/` holds one translated file for each
English file, with the same name and the same lines. `src/check_i18n.py <lang>` compares the two, and the build stops if
they differ.

## Format rules

1. **Line by line.** The translated file has exactly the same lines as the English file, in the same order: the same
   blank lines, and each line starts with the same marker (`# `, `~ `, `## `, `### `, `- `, `-> `, or none).
   Never merge, split, add or drop a line.
2. Keep the inline marks: `**bold**`, `*italic*`, ` \\ ` (line break), ` | `, and the trailing ` →` on `-> ` lines
   (also in Arabic: the page turns the arrow round by itself). The same number of each on a line as in English.
3. In `- **Name** — description` items keep the spaced em dash ` — ` right after the bold name. Do not use an em dash
   anywhere else unless the English line has one there.
4. `Label: value` lines keep the colon followed by one space.
5. Numbers, years, article and law numbers, telephone numbers, email addresses: the same values, in Western digits
   (0-9), also in Arabic.
6. Lines in square brackets `[...]` are notes that the site does not show: translate them briefly, keep the brackets.
7. UTF-8 without BOM.
8. Double quotes: only the straight `"` in Turkish and « » in Arabic. Never the curly double quotes (a hook on this
   computer refuses any file that contains them). The apostrophe ’ is fine.

## Translation rules

- Complete and faithful: no statement, condition, "where applicable", "subject to", "may" or "generally" is dropped,
  added, strengthened or weakened. This is a law firm: a promise the English does not make is a serious error.
- Write as a lawyer in that language would for a law firm's website: formal, natural, idiomatic, not word for word.
  Rebuild the sentence where the language needs it. Short paired taglines ("Sector Knowledge. Focused Advice.") stay
  short and paired: two short phrases, each with its full stop, with a similar length to the English.
- Headings and list names are noun phrases and stay short: they stand in narrow columns.
- Use the glossary terms exactly. Where a term is missing, use the term of Syrian legislation (Arabic) or the
  established Turkish legal term, and the same one throughout.
- Never invent the official name of a law or institution. If you are not sure of it, translate the English plainly and
  report it.
- Never describe the firm as "ranked", "recommended", "leading", "best" or the like.
- Arabic: Modern Standard Arabic in Syrian legal usage; Arabic punctuation (، ؛ ؟), quotation marks « »; no diacritics
  except where a word would be misread; the firm speaks as «نحن» / «مكتبنا» where the English says "we" / "our".
- Turkish: formal register, "siz" form; correct ı/İ and suffixes with ’ after proper names
  (Suriye’de, Baba Hukuk Bürosu’nun). Headings in Title Case, with "ve" in lower case. "Included" is always
  spelled dâhil (dâhildir, dâhilinde), as in the TDK dictionary.

## Names (both languages)

| English | Arabic | Turkish |
|---|---|---|
| Baba Law Firm | مكتب بابا للمحاماة | Baba Hukuk Bürosu |
| the Firm (defined term) | المكتب | Büro |
| Dr. Mohamad Baba | الدكتور محمد بابا | Dr. Mohamad Baba |
| Dr. Baba | الدكتور بابا | Dr. Baba |
| Tawfeeq Baba | توفيق بابا | Tawfeeq Baba |
| Managing Partner | الشريك المدير | Yönetici Ortak |
| Senior Counsel | كبير المستشارين القانونيين | Kıdemli Hukuk Danışmanı |
| Senior Associate | محامٍ أول | Kıdemli Avukat |
| Former President of the Syrian Council of State | رئيس مجلس الدولة السوري سابقاً | Suriye Danıştayı Eski Başkanı |
| lawyer / lawyers | محامٍ / محامون | avukat / avukatlar |
| client(s) | موكل / موكلون (no shadda) | müvekkil / müvekkiller |
| Damascus, Syria | دمشق، سوريا | Şam, Suriye |
| Syria | سوريا (always with alif, Hani 18 Dec 2026; the adjective "Syrian" after a feminine or plural noun stays سورية, e.g. جهات حكومية سورية) | Suriye |
| Aleppo | حلب | Halep |
| Mazzeh Highway, Al-Iskan Building, 8th Floor, next to the Ministry of Justice, Damascus, Syria | أوتوستراد المزة، عمارة الإسكان، الطابق 8، بجانب وزارة العدل، دمشق، سوريا | Mezze Otoyolu, Al-Iskan Binası, 8. Kat, Adalet Bakanlığı yanı, Şam, Suriye |
| Mazzeh Highway, Al-Iskan Building, 8th Floor | أوتوستراد المزة، عمارة الإسكان، الطابق 8 | Mezze Otoyolu, Al-Iskan Binası, 8. Kat |
| P.O. Box 7777, Damascus | ص.ب. 7777، دمشق | P.K. 7777, Şam |
| PhD in Private Law | دكتوراه في القانون الخاص | Özel Hukuk Doktorası |
| Fordham University School of Law | كلية الحقوق في جامعة فوردهام | Fordham Üniversitesi Hukuk Fakültesi |
| Islamic University of Lebanon | الجامعة الإسلامية في لبنان | Lübnan İslam Üniversitesi |
| Beirut Arab University | جامعة بيروت العربية | Beyrut Arap Üniversitesi |
| University of Aleppo | جامعة حلب | Halep Üniversitesi |
| Syrian Bar Association, Damascus Branch | نقابة المحامين في سوريا، فرع دمشق | Suriye Barolar Birliği, Şam Şubesi |
| International Chamber of Commerce (ICC) | غرفة التجارة الدولية (ICC) | Milletlerarası Ticaret Odası (ICC) |
| The Role of National Courts in Arbitration Cases | دور القضاء الوطني في قضايا التحكيم | Tahkim Davalarında Ulusal Mahkemelerin Rolü |
| Arbitration in Administrative Contracts under Syrian Law | التحكيم في العقود الإدارية في القانون السوري | Suriye Hukukunda İdari Sözleşmelerde Tahkim |

## Fixed headings and labels (exactly these, wherever the English line is exactly this)

| English | Arabic | Turkish |
|---|---|---|
| Home | الرئيسية | Ana Sayfa |
| Our Firm | مكتبنا | Büromuz |
| Our People | فريقنا | Ekibimiz |
| Capabilities | مجالات الممارسة | Çalışma Alanları |
| Industries | القطاعات | Sektörler |
| Contact | اتصل بنا | İletişim |
| Careers | الوظائف | Kariyer |
| Privacy Policy | سياسة الخصوصية | Gizlilik Politikası |
| Cookie Policy | سياسة ملفات تعريف الارتباط | Çerez Politikası |
| Cookie Settings | إعدادات ملفات تعريف الارتباط | Çerez Ayarları |
| Legal Notice | إشعار قانوني | Yasal Uyarı |
| Contact page | صفحة الاتصال | İletişim sayfası |
| How We Assist | كيف نساعدكم | Nasıl Destek Oluyoruz |
| Our work includes: | يشمل عملنا: | Çalışmalarımız şunları kapsar: |
| Related Capabilities | مجالات ممارسة ذات صلة | İlgili Çalışma Alanları |
| Related Industries | قطاعات ذات صلة | İlgili Sektörler |
| Contact Us | تواصلوا معنا | Bize Ulaşın |
| Contact the Firm | تواصلوا مع المكتب | Büroyla İletişime Geçin |
| Explore Our Capabilities | تعرّفوا على مجالات ممارستنا | Çalışma Alanlarımızı Keşfedin |
| Explore Our Industries | تعرّفوا على القطاعات التي نخدمها | Sektörlerimizi Keşfedin |
| Meet Our People | تعرّفوا على فريقنا | Ekibimizle Tanışın |
| View Profile | عرض السيرة المهنية | Profili Görüntüle |
| Discuss Your Next Step in Syria. | لنناقش خطوتكم القادمة في سوريا. | Suriye’deki Bir Sonraki Adımınızı Konuşalım. |
| Sector Knowledge. Focused Advice. | معرفة بالقطاعات. ومشورة مركّزة. | Sektör Bilgisi. Odaklı Danışmanlık. |

Languages of the firm: Arabic, English, French = العربية، الإنجليزية، الفرنسية = Arapça, İngilizce, Fransızca.

**Links inside sentences.** Where an English sentence names the Privacy Policy, the Cookie Policy, the Contact page or
Cookie Settings, the translated sentence must contain the exact string of the table, unbroken. Arabic: a prefix that
changes the string (لـ before a word with ال) is to be avoided by rewording. Turkish suffixes may follow:
Gizlilik Politikası’nı, İletişim sayfasından (here the string "İletişim sayfası" stays whole).
`Cookie Settings →` keeps its arrow. In `contact.txt` the Careers line must END with `الوظائف →` / `Kariyer →`, with a
space and one single word before the arrow.

## Practice areas and industries (exactly these in the "Related ..." lists, page titles and the home list)

| English | Arabic | Turkish |
|---|---|---|
| Company Formation & Corporate Structuring | تأسيس الشركات وهيكلتها | Şirket Kuruluşu ve Kurumsal Yapılandırma |
| Corporate Governance & Compliance | حوكمة الشركات والامتثال | Kurumsal Yönetim ve Uyum |
| Corporate & Commercial | الشركات والمعاملات التجارية | Şirketler ve Ticaret Hukuku |
| Mergers, Acquisitions & Restructuring | الاندماج والاستحواذ وإعادة الهيكلة | Birleşme, Devralma ve Yeniden Yapılandırma |
| Foreign Investment & Market Entry | الاستثمار الأجنبي ودخول السوق | Yabancı Yatırım ve Pazara Giriş |
| Market & Feasibility Studies | دراسات السوق والجدوى | Pazar ve Fizibilite Çalışmaları |
| Banking & Finance | المصارف والتمويل | Bankacılık ve Finans |
| Regulatory Compliance & Sanctions | الامتثال التنظيمي والعقوبات | Mevzuata Uyum ve Yaptırımlar |
| Arbitration & Dispute Resolution | التحكيم وتسوية المنازعات | Tahkim ve Uyuşmazlık Çözümü |
| Projects, Construction & Infrastructure | المشاريع والإنشاءات والبنية التحتية | Projeler, İnşaat ve Altyapı |
| Real Estate & Development | العقارات والتطوير العقاري | Gayrimenkul ve Gayrimenkul Geliştirme |
| Employment | قانون العمل | İş Hukuku |
| Intellectual Property & Data Protection | الملكية الفكرية وحماية البيانات | Fikri Mülkiyet ve Veri Koruma |
| Technology & FinTech | التكنولوجيا والتقنيات المالية | Teknoloji ve FinTek |
| Tax & Customs | الضرائب والجمارك | Vergi ve Gümrük |
| Regulatory, Government & Public Procurement | الشؤون التنظيمية والحكومية والمشتريات العامة | Düzenleyici İşler, Kamu Kurumları ve Kamu İhaleleri |
| Administrative Law & Council of State Proceedings | القانون الإداري والدعاوى أمام مجلس الدولة | İdare Hukuku ve Danıştay Davaları |
| Banking & Financial Services | المصارف والخدمات المالية | Bankacılık ve Finansal Hizmetler |
| Construction & Infrastructure | الإنشاءات والبنية التحتية | İnşaat ve Altyapı |
| Real Estate & Urban Development | العقارات والتطوير العمراني | Gayrimenkul ve Kentsel Gelişim |
| Energy & Power | الطاقة والكهرباء | Enerji ve Elektrik |
| Telecommunications | الاتصالات | Telekomünikasyon |
| Aviation | الطيران | Havacılık |
| Manufacturing & Trade | الصناعة والتجارة | İmalat ve Ticaret |
| Hospitality & Tourism | الضيافة والسياحة | Konaklama ve Turizm |
| Healthcare & Life Sciences | الرعاية الصحية وعلوم الحياة | Sağlık ve Yaşam Bilimleri |
| Diplomatic Missions, International Organisations & NGOs | البعثات الدبلوماسية والمنظمات الدولية وغير الحكومية | Diplomatik Misyonlar, Uluslararası Kuruluşlar ve STK’lar |

## Laws

Arabic form: قانون الاستثمار رقم 18 لعام 2021، القانون رقم 12 لعام 2024، المرسوم التشريعي رقم 29 لعام 2011 (Legislative
Decree)، المرسوم رقم 114 لعام 2025 (Decree)، القرار رقم 188 لعام 1926 (Decision)، المادة 60 من ...
Turkish form: 2021 tarihli ve 18 sayılı Yatırım Kanunu; 2024 tarihli ve 12 sayılı Kanun; 2011 tarihli ve 29 sayılı
Kanun Hükmünde Kararname (Legislative Decree); 2025 tarihli ve 114 sayılı Kararname (Decree); 1926 tarihli ve 188
sayılı Karar (Decision); ... Kanunu’nun 60. maddesi (Article 60).

| English | Arabic | Turkish |
|---|---|---|
| Companies Law | قانون الشركات | Şirketler Kanunu |
| Investment Law No. 18 of 2021 | قانون الاستثمار رقم 18 لعام 2021 | 2021 tarihli ve 18 sayılı Yatırım Kanunu |
| Labour Law No. 17 of 2010 | قانون العمل رقم 17 لعام 2010 | 2010 tarihli ve 17 sayılı İş Kanunu |
| Arbitration Law No. 4 of 2008 | قانون التحكيم رقم 4 لعام 2008 | 2008 tarihli ve 4 sayılı Tahkim Kanunu |
| Code of Civil Procedure (Law No. 1 of 2016) | قانون أصول المحاكمات (القانون رقم 1 لعام 2016) | Hukuk Muhakemeleri Usulü Kanunu (2016 tarihli ve 1 sayılı Kanun) |
| Civil Code | القانون المدني | Medeni Kanun |
| Commercial Code (Law No. 33 of 2007) | قانون التجارة (القانون رقم 33 لعام 2007) | Ticaret Kanunu (2007 tarihli ve 33 sayılı Kanun) |
| Council of State Law No. 32 of 2019 | قانون مجلس الدولة رقم 32 لعام 2019 | 2019 tarihli ve 32 sayılı Danıştay Kanunu |
| Basic Law for State Employees (Law No. 50 of 2004) | القانون الأساسي للعاملين في الدولة (القانون رقم 50 لعام 2004) | Devlet Çalışanları Temel Kanunu (2004 tarihli ve 50 sayılı Kanun) |
| Public Contracts Law No. 51 of 2004 | قانون العقود العامة رقم 51 لعام 2004 | 2004 tarihli ve 51 sayılı Kamu Sözleşmeleri Kanunu |
| Public-Private Partnership Law (Law No. 5 of 2016) | قانون التشاركية بين القطاعين العام والخاص (القانون رقم 5 لعام 2016) | Kamu-Özel Ortaklığı Kanunu (2016 tarihli ve 5 sayılı Kanun) |
| Competition and Anti-Monopoly Law | قانون المنافسة ومنع الاحتكار | Rekabet ve Tekelin Önlenmesi Kanunu |
| Social Insurance Law | قانون التأمينات الاجتماعية | Sosyal Sigortalar Kanunu |
| Rent Law | قانون الإيجار | Kira Kanunu |
| Income Tax Law No. 24 of 2003 | قانون الضريبة على الدخل رقم 24 لعام 2003 | 2003 tarihli ve 24 sayılı Gelir Vergisi Kanunu |
| ... on the Central Bank of Syria and the Basic Monetary System | قانون مصرف سوريا المركزي ونظام النقد الأساسي | Suriye Merkez Bankası ve Temel Para Sistemi Kanunu |
| ... on Trademarks | الخاص بالعلامات الفارقة (elsewhere: العلامات التجارية) | Markalara İlişkin |
| ... on Patents | الخاص ببراءات الاختراع | Patentlere İlişkin |
| ... on the Protection of Copyright and Related Rights | الخاص بحماية حقوق المؤلف والحقوق المجاورة | Telif Hakkı ve Bağlantılı Hakların Korunmasına İlişkin |
| ... on the Protection of Electronic Personal Data | الخاص بحماية البيانات الشخصية الإلكترونية | Elektronik Kişisel Verilerin Korunmasına İlişkin |
| ... on Electronic Signatures and Network Services | الخاص بالتوقيع الإلكتروني وخدمات الشبكة | Elektronik İmza ve Ağ Hizmetlerine İlişkin |
| New York Convention on the Recognition and Enforcement of Foreign Arbitral Awards | اتفاقية نيويورك بشأن الاعتراف بقرارات التحكيم الأجنبية وتنفيذها | Yabancı Hakem Kararlarının Tanınması ve Tenfizi Hakkında New York Sözleşmesi |
| Harmonized Customs Tariff (Decree No. 110 of 2026) | التعريفة الجمركية المتناسقة (official name, SANA 18 May 2026) | Armonize Gümrük Tarifesi |
| Electronic Payment and Transfer System (Decision No. 1124 of 2026) | نظام الدفع والتحويل الإلكتروني (official name) | Elektronik Ödeme ve Transfer Sistemi |
| Caesar Syria Civilian Protection Act | قانون قيصر لحماية المدنيين في سوريا | Sezar Suriye Sivil Koruma Yasası |

## Institutions

| English | Arabic | Turkish |
|---|---|---|
| Council of State | مجلس الدولة | Danıştay (first mention: Suriye Danıştayı) |
| Supreme Administrative Court | المحكمة الإدارية العليا | Yüksek İdare Mahkemesi |
| administrative judiciary / courts | القضاء الإداري / المحاكم الإدارية | idari yargı / idare mahkemeleri |
| Court of Cassation | محكمة النقض | Temyiz Mahkemesi |
| First Criminal Chamber | الغرفة الجزائية الأولى | Birinci Ceza Dairesi |
| court(s) of first instance | محكمة البداية / محاكم البداية | ilk derece mahkemesi / mahkemeleri |
| investigating judge / indictment judge | قاضي تحقيق / قاضي إحالة | soruşturma hâkimi / iddianame hâkimi |
| Chief Public Prosecutor | المحامي العام الأول | Başsavcı |
| Judicial Inspection Department | إدارة التفتيش القضائي | Adli Teftiş Dairesi |
| Licence in Law | إجازة في الحقوق | Hukuk Lisansı |
| Central Bank of Syria | مصرف سوريا المركزي | Suriye Merkez Bankası |
| Council of Money and Credit | مجلس النقد والتسليف | Para ve Kredi Kurulu |
| Commission for Combating Money Laundering and Terrorism Financing | هيئة مكافحة غسل الأموال وتمويل الإرهاب | Kara Para Aklama ve Terörizmin Finansmanıyla Mücadele Komisyonu |
| Syrian Investment Authority | هيئة الاستثمار السورية | Suriye Yatırım Kurumu |
| Supreme Council for Economic Development | المجلس الأعلى للتنمية الاقتصادية | Ekonomik Kalkınma Yüksek Konseyi |
| Competition Protection and Anti-Monopoly Commission | هيئة حماية المنافسة ومنع الاحتكار | Rekabetin Korunması ve Tekelin Önlenmesi Komisyonu |
| General Authority for Border Crossings and Customs | الهيئة العامة للمنافذ والجمارك | Sınır Kapıları ve Gümrükler Genel İdaresi |
| General Authority for Real Estate Development and Investment | الهيئة العامة للتطوير والاستثمار العقاري | Gayrimenkul Geliştirme ve Yatırım Genel İdaresi |
| General Authority of Civil Aviation and Air Transport | الهيئة العامة للطيران المدني والنقل الجوي | Sivil Havacılık ve Hava Taşımacılığı Genel İdaresi |
| General Establishment for Free Zones | المؤسسة العامة للمناطق الحرة | Serbest Bölgeler Genel Kurumu |
| General Housing Establishment | المؤسسة العامة للإسكان | Konut Genel Kurumu |
| Personal Data Protection Authority | هيئة حماية البيانات الشخصية | Kişisel Verileri Koruma Kurumu |
| Syrian Commission on Financial Markets and Securities | هيئة الأوراق والأسواق المالية السورية | Suriye Finansal Piyasalar ve Menkul Kıymetler Komisyonu |
| Syrian Insurance Supervisory Commission | هيئة الإشراف على التأمين السورية | Suriye Sigorta Denetleme Komisyonu |
| Syrian Telecommunications and Post Regulatory Authority | الهيئة الناظمة للاتصالات والبريد | Suriye Telekomünikasyon ve Posta Düzenleme Kurumu |
| Syrian Petroleum Company | الشركة السورية للبترول | Suriye Petrol Şirketi |
| Real Estate Bank | المصرف العقاري | Emlak Bankası |
| Commercial Registry | السجل التجاري | Ticaret Sicili |
| Real Estate Registry / Land Registry | السجل العقاري | Tapu Sicili |
| Ministry of Justice | وزارة العدل | Adalet Bakanlığı |
| Ministry of Economy and Foreign Trade | وزارة الاقتصاد والتجارة الخارجية | Ekonomi ve Dış Ticaret Bakanlığı |
| Ministry of Communications and Information Technology | وزارة الاتصالات وتقانة المعلومات | İletişim ve Bilgi Teknolojileri Bakanlığı |
| Ministry of Social Affairs and Labour | وزارة الشؤون الاجتماعية والعمل | Sosyal İşler ve Çalışma Bakanlığı |
| Ministry of Public Works and Housing | وزارة الأشغال العامة والإسكان | Bayındırlık ve İskân Bakanlığı |
| Ministry of Local Administration and Environment | وزارة الإدارة المحلية والبيئة | Yerel Yönetim ve Çevre Bakanlığı |
| Ministry of Foreign Affairs and Expatriates | وزارة الخارجية والمغتربين | Dışişleri ve Gurbetçiler Bakanlığı |
| Ministry of Energy / Health / Industry / Tourism / Transport | وزارة الطاقة / الصحة / الصناعة / السياحة / النقل | Enerji / Sağlık / Sanayi / Turizm / Ulaştırma Bakanlığı |

## Legal terms

| English | Arabic | Turkish |
|---|---|---|
| legal advice | المشورة القانونية | hukuki danışmanlık |
| representation | التمثيل القانوني | temsil |
| dispute resolution | تسوية المنازعات | uyuşmazlık çözümü |
| commercial litigation | التقاضي التجاري | ticari davalar |
| arbitration / arbitral tribunal / arbitral award | التحكيم / هيئة التحكيم / حكم التحكيم | tahkim / hakem heyeti / hakem kararı |
| presiding arbitrator, chair of arbitral tribunals | محكم مرجح ورئيس هيئات تحكيم | başhakem ve hakem heyeti başkanı |
| enforcement (of awards, foreign judgments) | التنفيذ / إكساء صيغة التنفيذ (exequatur) | icra / tenfiz |
| public authorities / public entity | الجهات العامة / جهة عامة | kamu makamları / kamu kurumu |
| administrative decision / administrative contract | القرار الإداري / العقد الإداري | idari karar / idari sözleşme |
| action for annulment / compensation claim | دعوى الإلغاء / دعوى التعويض | iptal davası / tazminat davası |
| suspension of execution | وقف التنفيذ | yürütmenin durdurulması |
| administrative grievance | التظلم الإداري | idari itiraz |
| admissibility | شروط قبول الدعوى | davanın kabul edilebilirliği |
| limited liability company / joint-stock company | شركة محدودة المسؤولية / شركة مساهمة | limited şirket / anonim şirket |
| holding company | شركة قابضة | holding şirketi |
| branch / representative office | فرع / مكتب تمثيلي | şube / temsilcilik ofisi |
| articles of association | النظام الأساسي | ana sözleşme |
| shareholders / general assembly / board of directors | المساهمون (الشركاء for an LLC) / الهيئة العامة / مجلس الإدارة | pay sahipleri / genel kurul / yönetim kurulu |
| due diligence | العناية الواجبة (legal due diligence: الفحص القانوني النافي للجهالة) | hukuki durum tespiti (counterparties: durum tespiti) |
| joint venture | مشروع مشترك | ortak girişim |
| commercial agency / distribution | الوكالة التجارية / التوزيع | ticari acentelik / distribütörlük |
| licence / permit / approval | ترخيص / تصريح / موافقة | lisans / izin / onay |
| compliance | الامتثال | uyum |
| sanctions (international) / penalties | العقوبات / الجزاءات (tax and customs penalties: الغرامات, Hani 18 Dec 2026) | yaptırımlar / cezalar |
| anti-money laundering | مكافحة غسل الأموال | kara para aklamayla mücadele |
| foreign exchange | القطع الأجنبي | döviz |
| security (collateral) / mortgage / guarantee | الضمانات / الرهن / الكفالة | teminat / ipotek / garanti |
| off-plan sales | البيع على المخطط | proje üzerinden satış |
| expropriation | الاستملاك | kamulaştırma |
| title (real estate) | الملكية / سند الملكية | mülkiyet / tapu |
| tender / public procurement | مناقصة / المشتريات العامة | ihale / kamu ihaleleri |
| performance bond / bid bond | كفالة حسن التنفيذ / الكفالة الأولية | kesin teminat / geçici teminat |
| force majeure | القوة القاهرة | mücbir sebep |
| governing law / jurisdiction | القانون الواجب التطبيق / الاختصاص القضائي | uygulanacak hukuk / yargı yetkisi |
| social insurance / termination | التأمينات الاجتماعية / إنهاء العقد | sosyal sigorta / fesih |
| trademark / patent / copyright | العلامة التجارية / براءة الاختراع / حقوق المؤلف | marka / patent / telif hakkı |
| personal data / controller / processor / consent | البيانات الشخصية / المتحكم / المعالج / الموافقة | kişisel veri / veri sorumlusu / veri işleyen / rıza |
| withholding tax | الضريبة المقتطعة من المنبع | stopaj |
| lawyer–client relationship | علاقة محامٍ بموكل | avukat–müvekkil ilişkisi |
| privileged (communications) | مشمول بالسرية المهنية | avukat–müvekkil gizliliği kapsamında |
| conflicts check | التحقق من عدم وجود تعارض في المصالح | menfaat çatışması kontrolü |
| terms of engagement | شروط التوكيل | vekâlet koşulları |
| where applicable / subject to | عند الاقتضاء / مع مراعاة، رهناً بـ | uygulanabildiği ölçüde / ... saklı kalmak kaydıyla |
