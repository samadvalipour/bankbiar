import json,re,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1] if Path(__file__).parent.name=='scripts' else Path('/workspace/scratch/dbc25964eedc/bankbiar')
SOURCE=ROOT/'scripts/english-source'
if not SOURCE.exists():SOURCE=Path('/workspace/scratch/dbc25964eedc/tmp/word-work')
URL=re.compile(r'https?://\S+')
def matches(text):
 ranges=[m.span() for m in URL.finditer(text)]
 return [m for m in TOKEN.finditer(text) if not any(a<=m.start()<b for a,b in ranges)]
TOKEN=re.compile(r"[A-Za-z]+(?:[’'][A-Za-z]+)?")
def key(s):return s.lower().replace('’',"'")
gloss={};families={}
for line in (SOURCE/'glossary.txt').read_text().splitlines():
 names,value=line.strip().split('=',1)
 for word in names.split():gloss[word]=value;families[word]=names.split()
examples=[]
for line in (SOURCE/'examples.txt').read_text().splitlines():
 en,fa=line.split('|');examples.append({'en':en,'fa':fa,'words':{key(t[0]) for t in TOKEN.finditer(en)}})
overrides_path=SOURCE/'context-overrides.json'
CONTEXT_OVERRIDES=json.loads(overrides_path.read_text()) if overrides_path.exists() else {}

def contextual_override(exam,question,scope,text,match,sense,en,fa):
 config=CONTEXT_OVERRIDES.get(exam)
 if not config:return sense,en,fa
 word=key(match[0]);entry=config['entries'].get(word)
 if entry:sense,en,fa=entry['meaning'],entry['example'],entry['translation']
 low=text.lower().replace('’',"'")
 for rule in config['rules']:
  if word not in rule['values']:continue
  if rule.get('numbers') and question['number'] not in rule['numbers']:continue
  if rule.get('fields') and scope not in rule['fields']:continue
  for phrase in re.finditer(r'\b'+re.escape(rule['phrase']).replace(r'\ ',r'\s+')+r'\b',low):
   if phrase.start()<=match.start()<phrase.end():
    sense,en,fa=rule['values'][word],rule['example'],rule['translation']
 return sense,en,fa
# Context-specific senses. Options remain labelled as options, not as completed sentences.
specific={
'build':'ساختن','built':'ساخته شد؛ شکل گذشته و سوم build','building':'ساختمان','complete':'کامل','completely':'به طور کامل','completes':'کامل می‌کند','cause':'علت','caused':'ایجادشده؛ باعث‌شده','causes':'علت‌ها','cover':'پوشش دادن؛ تأمین کردن','covering':'پوشش','develop':'شکل گرفتن؛ رشد کردن','developed':'پرورش داد','deposit':'سپرده‌گذاری کردن','depositing':'سپرده‌گذاری کردن','deposits':'سپرده‌ها','do':'فعل کمکی یا انجام دادن','does':'فعل کمکی حال ساده برای فاعل مفرد','doing':'انجام دادن','done':'انجام داده؛ شکل سوم do','falls':'افت می‌کند','form':'تشکیل دادن','forms':'فرم‌ها','frequent':'مکرر','frequents':'مرتب به جایی می‌رود','lives':'جان‌ها؛ زندگی‌ها','live':'زندگی کردن','living':'زنده؛ در حال زندگی','meaning':'معنی','meanings':'معنی‌ها','means':'یعنی؛ معنی می‌دهد','mine':'مال من','needed':'مورد نیاز','needs':'نیاز دارد','off':'جدا؛ خاموش در ترکیب مربوط','pay':'پرداخت کردن','paying':'پرداخت کردن','pays':'پرداخت می‌کند','running':'دویدن','runs':'اداره می‌کند','separate':'جدا کردن','separately':'به صورت جداگانه','separating':'جدا شدن','structure':'ساختار','structured':'ساختاربندی‌شده','study':'مطالعه','studying':'تحصیل کردن','subject':'اسم یا موضوع مورد بحث','subjects':'موضوع‌ها','the':'حرف تعریف معین؛ به اسم مشخص بعد از خود اشاره می‌کند','time':'زمان','times':'بار؛ مرتبه','visit':'بازدید کردن','visiting':'مراجعه کردن','visitors':'بازدیدکنندگان','week':'هفته','weeks':'هفته‌ها','weekend':'آخرهفته','weekends':'آخرهفته‌ها','woman':'زن','women':'زنان','work':'کار کردن','working':'شاغل','workers':'کارگران','works':'کار می‌کند','written':'نوشته‌شده','writing':'نوشتن','mean':'معنی دادن','charge':'هزینهٔ برداشت‌شده از حساب','charges':'هزینه‌های برداشت‌شده از حساب','account':'حساب بانکی','bank':'بانک','light':'نور','material':'مطالب آموزشی','cold':'سرد','support':'حمایت کردن','that':'که؛ ضمیر یا حرف ربط، بسته به ساخت','which':'کدام؛ یا ضمیر موصولی برای چیزها','who':'که؛ ضمیر موصولی برای اشخاص','by':'توسط','on':'روی؛ در ترکیب فعلی تابع آن ترکیب است','as':'به عنوان','to':'نشانهٔ مصدر یا حرف اضافه، متناسب با عبارت','for':'برای','of':'ـِ؛ رابطهٔ وابستگی میان اسم‌ها','in':'در','at':'در؛ اشاره به زمان یا مکان مشخص','over':'بالای؛ بیش از','up':'بخشی از فعل چندکلمه‌ای؛ معنی به کل ترکیب وابسته است','get':'گرفتن','got':'گرفت','good':'خوب','find':'متوجه شدن؛ یافتن','kind':'مهربان','play':'پخش شدن یا نواختن','playing':'پخش می‌شود؛ در حال پخش','plays':'پخش می‌شود','played':'پخش کرده است','travel':'سفر کردن','passed':'قبول شد','pass':'قبول شدن','shot':'در shot down: ردشده','functions':'کارکردها','object':'چیز یا پدیدهٔ مورد توصیف','state':'بیان کردن','they':'آن‌ها','it':'آن؛ ضمیر اشاره به موضوع جمله','there':'در ساخت there is/are: بیان وجود داشتن','those':'آن‌ها؛ آن موارد','this':'این','these':'این‌ها؛ این موارد','then':'سپس','such':'چنین؛ با درجهٔ شدت در ساخت such ... that','so':'بنابراین؛ یا آن‌قدر در ساخت so ... that','too':'بیش از حد','any':'هر؛ هرگونه','some':'مقداری؛ چند','anywhere':'هرجا','many':'بسیاری','more':'بیشتر','most':'بیشترِ؛ بیشترین','all':'همه','once':'یک بار','ever':'تاکنون','where':'کجا','when':'وقتی','what':'چه؛ آنچه','how':'چگونه','while':'درحالی‌که','into':'به داخل','from':'از','with':'با','through':'از میان؛ از طریق','under':'زیر','out':'بیرون','down':'پایین','only':'فقط','farhad':'فرهاد؛ نام گویندهٔ گفتگو','b':'نشانهٔ گویندهٔ دوم گفتگو','a':'یک؛ حرف تعریف نامعین','s':'پسوند صرفی یا ملکی در متن','percent':'درصد'
}
# Phrases take precedence over isolated dictionary senses. No answer is inferred or changed.
PHRASES=[
('have to',{'have':'باید؛ جزئی از have to برای بیان ضرورت','to':'جزئی از have to؛ کل ترکیب یعنی «باید»'}),
('has to',{'has':'باید؛ در ترکیب has to','to':'جزئی از has to برای بیان ضرورت'}),
('had to',{'had':'مجبور بود؛ در ترکیب had to','to':'جزئی از had to؛ بیان اجبار در گذشته'}),
("don't have to",{"don't":'لازم نیست؛ منفیِ ضرورت در don’t have to','have':'در don’t have to: لازم نیست','to':'جزئی از don’t have to برای بیان نبود ضرورت'}),
('used to',{'used':'قبلاً عادت داشت؛ در used to','to':'جزئی از used to برای بیان عادت در گذشته'}),
('going to',{'going':'قرار است؛ در going to برای آینده','to':'جزئی از going to برای بیان آینده'}),
('get married',{'get':'ازدواج کردن؛ در get married','married':'ازدواج‌کرده؛ در get married یعنی ازدواج کردن'}),
('got off',{'got':'پیاده شد؛ در got off','off':'در got off the plane: پیاده شدن از هواپیما'}),
('take care of',{'take':'مراقبت کردن؛ در take care of','care':'مراقبت؛ در take care of','of':'جزئی از take care of به معنی مراقبت از'}),
('give up',{'give':'دست کشیدن؛ در give up','up':'جزئی از give up؛ کل ترکیب یعنی دست کشیدن'}),
('gave up',{'gave':'دست کشید؛ در gave up','up':'جزئی از gave up؛ کل ترکیب یعنی دست کشید'}),
('make up',{'make':'تشکیل دادن؛ در make up','up':'جزئی از make up به معنی تشکیل دادن'}),
('makes up',{'makes':'تشکیل می‌دهد؛ در makes up','up':'جزئی از makes up؛ کل ترکیب یعنی تشکیل می‌دهد'}),
('made up',{'made':'ساخته‌شده؛ دربارهٔ ساخته شدن واژه‌های عامیانه','up':'جزئی از made up؛ در این بافت یعنی ساخته‌شده'}),
('dark horse',{'dark':'پیش‌بینی‌نشده؛ در اصطلاح dark horse','horse':'در dark horse: فردی که شاید برخلاف انتظار برنده شود'}),
('front runner',{'front':'پیشتاز؛ بخشی از front runner','runner':'نامزد پیشتاز؛ در front runner، نه صرفاً دونده'}),
('shot down',{'shot':'رد می‌شوند؛ در shot down درباره دارو یا پیشنهاد','down':'جزئی از shot down به معنی رد کردن'}),
('account for',{'account':'لحاظ کردن؛ در account for','for':'جزئی از account for؛ به حساب آوردنِ چیزی'}),
('cold medicine',{'cold':'سرماخوردگی؛ در cold medicine، نه سرد','medicine':'داروی سرماخوردگی؛ اسم دارو'}),
('bad cold',{'cold':'سرماخوردگی؛ نام بیماری','bad':'شدید؛ در توصیف سرماخوردگی'}),
('pay attention',{'pay':'توجه کردن؛ در pay attention','attention':'توجه؛ در pay attention'}),
('pays no attention',{'pays':'توجه نمی‌کند؛ در pays no attention','no':'هیچ؛ اینجا توجه نداشتن را می‌رساند','attention':'توجه؛ در ترکیب pay attention'}),
('paying bills',{'paying':'پرداخت کردن قبض‌ها','bills':'قبض‌ها یا صورت‌حساب‌های قابل پرداخت'}),
('make better decisions',{'make':'گرفتن تصمیم؛ در make decisions','decisions':'تصمیم‌ها'}),
('making noise',{'making':'سروصدا کردن؛ در make noise','noise':'سروصدا'}),
('making financial',{'making':'باعث شدنِ؛ در making ... faster'}),
('get what',{'get':'فهمیدن؛ اینجا به معنی گرفتن فیزیکی نیست','what':'آنچه؛ گفتهٔ طرف مقابل'}),
('at last',{'at':'جزئی از at last؛ در پایان','last':'بالاخره؛ در at last'}),
('at least',{'at':'جزئی از at least؛ دست‌کم','least':'کم؛ در at least یعنی دست‌کم'}),
('at first',{'at':'جزئی از at first؛ در ابتدا','first':'ابتدا؛ در at first'}),
('for instance',{'for':'جزئی از for instance؛ برای مثال','instance':'مثال؛ کل for instance یعنی برای نمونه'}),
('for example',{'for':'جزئی از for example؛ برای مثال','example':'مثال؛ در for example'}),
('in fact',{'in':'جزئی از in fact؛ در واقع','fact':'واقعیت؛ در in fact یعنی در واقع'}),
('in addition',{'in':'جزئی از in addition؛ علاوه بر این','addition':'اضافه؛ در in addition یعنی علاوه بر این'}),
('such as',{'such':'برای مثال؛ در such as','as':'مانند؛ در such as'}),
('instead of',{'instead':'به جای؛ در instead of','of':'جزئی از instead of به معنی به جای'}),
('rather than',{'rather':'به جای؛ در rather than','than':'جزئی از rather than برای ترجیح یک مورد بر دیگری'}),
('on average',{'on':'جزئی از on average؛ به طور میانگین','average':'میانگین'}),
('a lot of',{'a':'جزئی از a lot of؛ مقدار زیادی','lot':'زیاد؛ در a lot of','of':'جزئی از a lot of؛ تعداد یا مقدار زیادی از'}),
('let alone',{'let':'چه برسد به؛ در let alone','alone':'جزئی از let alone به معنی چه برسد به'}),
('turn off',{'turn':'خاموش کردن؛ در turn off','off':'خاموش؛ در turn off'}),
('hard drive',{'hard':'جزئی از hard drive؛ هارددیسک','drive':'دیسک ذخیره‌سازی؛ در hard drive'}),
('get the internship',{'get':'پذیرفته شدن؛ گرفتن موقعیت کارآموزی'}),
('got something',{'got':'تهیه کردم؛ چیزی از داروخانه گرفتم'}),
('come back',{'come':'برگشتن؛ در come back','back':'بازگشت؛ در come back'}),
('came back',{'came':'برگشت؛ در came back','back':'برگشتن؛ نتیجه‌ها از آزمایشگاه برگشتند'}),
('a day off',{'off':'مرخصی؛ در a day off'}),
('go together',{'go':'همراه و ملازم بودن؛ در go together','together':'با هم؛ عشق و ازدواج همراه هم تلقی می‌شوند'}),
('go on a picnic',{'go':'رفتن به گردش','on':'حرف اضافهٔ go on a picnic'}),
('refers to',{'refers':'به ... برمی‌گردد؛ اشاره می‌کند','to':'به؛ حرف اضافهٔ refers to'}),
('rely on',{'on':'به؛ در rely on یعنی تکیه کردن به'}),
('insists on',{'on':'بر؛ در insists on یعنی اصرار کردن بر'}),
('depends on',{'on':'به؛ در depends on یعنی بستگی داشتن به'}),
('so that',{'so':'تا؛ جزئی از so that برای بیان هدف','that':'تا؛ جزئی از so that برای بیان هدف'}),
('known as',{'as':'به عنوان؛ در known as'}),
]
# Sense choices tied to individual questions, especially nouns that change meaning.
QUESTION={
('mellat-1401-general',3):{'what':'چه؛ در what time یعنی «چه ساعتی»','time':'ساعت؛ در پرسش از ساعت','it':'ضمیر غیرشخصی در بیان ساعت؛ ترجمهٔ مستقل ندارد'},
('mellat-1401-general',4):{'good':'فایده؛ در do someone good','done':'فایده داشته‌اند؛ بخشی از have not done ... good'},
('mellat-1401-general',6):{'find':'متوجه می‌شوم؛ در I find ...','high':'زیاد؛ درباره هزینهٔ سفر'},
('mellat-1400-general',1):{'had':'از کسی خواستم یا ترتیبی دادم کاری انجام دهد؛ ساخت سببی have'},
('mellat-1400-general',4):{'have':'داشتنِ خودرو؛ اینجا فعل اصلی است'},
('mellat-1400-general',9):{'provided':'فراهم‌شده؛ در provided with یعنی مجهز به'},
('mellat-1400-general',10):{'kind':'مهربان؛ وصف حالت چهره'},
('saderat-1394-general',55):{'support':'تأمین معاش؛ پرداخت هزینهٔ زندگی'},
('saderat-1403-general',64):{'strain':'سویهٔ میکروبی؛ نه فشار یا کشش'},
('sina-1403-general',85):{'travel':'عبور یا منتقل شدنِ گرما و برق؛ نه سفر تفریحی'},
('sina-1403-general',89):{'taking':'گذراندنِ کلاس؛ در take a class','take':'گذراندن یا شرکت کردن در کلاس'},
('sina-1403-general',92):{'runs':'اداره می‌کند؛ دربارهٔ کسب‌وکار'},
('sina-1404-general',92):{'cold':'سرماخوردگی؛ در ترکیب cold medicine','medicine':'دارو؛ در ترکیب داروی سرماخوردگی'},
('sina-1404-general',94):{'lives':'جان‌ها؛ زندگی افراد؛ جمع اسم life'},
('sina-1405-general',41):{'study':'پژوهش؛ در latest study','method':'روش اندازه‌گیری'},
('refah-1402-general',66):{'broad':'گسترده؛ دربارهٔ دانش پزشک','medicine':'علم پزشکی؛ نه یک داروی خاص'},
('refah-1402-general',68):{'entry':'مدخل فرهنگ لغت؛ نه ورود به مکان'},
('refah-1402-general',69):{'career':'مسیر تحصیلی؛ در academic career'},
('refah-1402-general',70):{'subjects':'موضوع‌ها؛ مبنای چیدمان کتاب‌ها'},
('refah-1402-general',73):{'material':'مطالب درسی؛ محتوایی که مدرس به آن پرداخته است','touched':'به مطلب پرداخته شده؛ کاربرد آموزشی، با touch on طبیعی‌تر است'},
('refah-1404-general',85):{'pays':'توجه کردن؛ در pay attention','gets':'دریافت می‌کند؛ در این گزینه به‌تنهایی','attention':'توجه'},
('refah-1404-general',97):{'interest':'سود سپرده؛ نه علاقه'},
}
# Additional grammar and context resolution is by occurrence, not a merged word entry.
def meaning(word,scope,text,m,exam,q):
 w=key(word);base=specific.get(w,gloss[w].split('؛')[0]);start,end=m.span();surround=text[max(0,start-55):min(len(text),end+70)];low=text.lower().replace('’',"'")
 base=QUESTION.get((exam,q['number']),{}).get(w,base)
 if w in ['has','have','had']:
  following=[key(t[0]) for t in TOKEN.finditer(text[end:]) if key(t[0]) not in ['only','ever','already','never','not','just']][:3]
  if following and (following[0].endswith('ed') or following[0] in ['been','read','tried','played','watched','forgotten','caught','thought','transformed','brought','introduced','made','used','had']):
   base='فعل کمکیِ زمان کامل؛ اینجا معنی مستقل «داشتن» نمی‌دهد'
  elif w=='had':base='داشت؛ یا فعل کمکی گذشته کامل در ساخت مربوط'
  else:base='داشتن؛ صورت فعل با فاعل جمله هماهنگ شده است'
 if w in ['is','are','am','was','were','be']:
  base={'is':'است','are':'هستند','am':'هستم','was':'بود','were':'بودند','be':'بودن؛ شکل سادهٔ be'}[w]
  follow=[key(t[0]) for t in TOKEN.finditer(text[end:])][:1]
  if follow and follow[0].endswith('ing'):base='فعل کمکیِ استمراری؛ انجام شدن کار در آن زمان را می‌رساند'
  elif follow and (follow[0].endswith('ed') or follow[0] in ['spoken','known','built','given','made','seen','held','written','found','taken','forgotten']):base='فعل کمکیِ مجهول؛ کار روی فاعل انجام می‌شود'
 if w in ['must','should','could','would','will']:
  after=low[end:].lstrip()
  if after.startswith('have') and w in ['must','should']:
   base='حتماً؛ برای استنباط قوی دربارهٔ گذشته در must have' if w=='must' else 'باید انجام می‌شد، اما نشده؛ در should have برای سرزنش گذشته'
 if w=='to':
  nextwords=[key(t[0]) for t in TOKEN.finditer(text[end:])][:1]
  base='نشانهٔ مصدر؛ فعل بعدی را به ساخت قبل وصل می‌کند و معنی مستقل ندارد'
  if nextwords and nextwords[0] in ['john','us','me','him','her','them','you','the','their','our','my','bank','borrowers','marriage','death','others']:base='به؛ حرف اضافه برای مقصد یا گیرنده'
 if w=='on':base='روی؛ حرف اضافهٔ مکان، یا حرف اضافهٔ ترکیب فعلیِ همین عبارت'
 if w=='like':base='دوست داشتن' if re.search(r'\b(i|you|we|they|do you)\s*$',low[:start]) else 'مانند؛ برای معرفی مثال'
 if w=='it' and 'what time' in low:base='ضمیر غیرشخصی در پرسش ساعت؛ ترجمهٔ مستقل ندارد'
 if w=='what' and re.match(r'\s+(you|he|she|his|her)',low[end:]):base='آنچه؛ چیزی که'
 if w=='when' and scope.startswith('options.'):base='چه زمانی؛ یا وقتی که در ساخت مربوط'
 if w=='light' and 'bulb' in low:base='روشنایی؛ در light bulb یعنی لامپ'
 if w=='find':base='متوجه شدن' if re.match(r'\s+the',low[end:]) and 'travel' in low else 'پیدا کردن؛ یافتن'
 if w=='building':base='ساختمان' if 'whole building' in low else 'ساختن؛ شکل ing فعل build'
 if w=='like' and scope.startswith('options.'):base='دوست داشتن؛ یا مانند در نقش حرف اضافه'
 if w=='that':
  base='که؛ بند وابسته را به جمله پیوند می‌دهد'
  if low[start-1:start] in ['‘',"'",'“','"']:base='واژهٔ that که سؤال دربارهٔ مرجع آن می‌پرسد'
  elif re.search(r'(read|give|watched)\s*$',low[:start]) or (start==0 and re.match(r'\s+comedy',low[end:])):base='آن؛ صفت اشاره به اسم یا چیزی مشخص'
  elif 'material' in low[max(0,start-30):start]:base='که؛ ضمیر موصولی با مرجع «مطالب درسی»'
 if w=='who':base='که؛ ضمیر موصولی برای شخصِ قبل از خود'
 if w=='which' and not scope.startswith('options.'):
  base='کدام؛ واژهٔ پرسشی' if start<5 or 'knowing' in low[max(0,start-20):start] else 'که؛ ضمیر موصولی برای اسم یا موضوع پیشین'
 if w=='building' and 'build' in low[max(0,start-8):start]:base='ساختن'
 if w=='light' and re.search(r'turn (it )?off|was on',low):base='چراغ'
 if w=='interest' and ('deposit' in low or 'bank' in low):base='سود سپرده؛ نه علاقه'
 if w=='account' and ('bank' in low or 'balance' in low or 'money' in low):base='حساب بانکی'
 if w=='material':base='مطالب درسی؛ محتوای آموزشی'
 if w=='paper' and 'mistake' in low:base='نوشته یا برگهٔ دانشجو'
 if w=='object' and ('verb' in low or 'participle' in low or 'have +' in low):base='مفعول؛ نقش دستوری در جمله'
 if w=='mean' or w=='means':base='یعنی؛ معنای واژه را می‌پرسد یا بیان می‌کند'
 if w=='by' and re.search(r'by\s+(throwing|doing)',low[start:]):base='با؛ بیان روش انجام کار'
 if w=='for' and re.match(r'\s+(three|two|an? |\d)',low[end:]):base='به مدت؛ برای بیان طول زمان'
 if w=='on' and re.match(r'\s+(love|his face|the radio)',low[end:]):base='دربارهٔ' if 'love' in low[end:end+15] else ('از؛ دربارهٔ پخش رادیویی' if 'radio' in low[end:end+20] else 'بر؛ روی چهره')
 if w=='as' and 'such as' not in low and re.search(r'\bas banks\b',low):base='وقتی که؛ هم‌زمان با آنلاین شدن بانک‌ها'
 if w=='live' and scope.startswith('text'):base='زندگی کردن'
 if w=='lives':base='جان‌ها؛ جمع اسم life'
 if w=='living':base='زنده؛ در living things یعنی موجودات زنده' if 'things' in low else 'که زندگی می‌کنند؛ دربارهٔ ساکنان شهرها'
 if w=='working':base='شاغل؛ در working women' if 'women' in low else 'کار کردن؛ شکل ing فعل work'
 if w=='taking':base='گذراندنِ کلاس' if 'class' in low else 'گرفتن؛ شکل ing فعل take'
 if w=='travel' and 'electricity' in low:base='منتقل شدن؛ دربارهٔ گرما و برق'
 if w=='support' and ('earn' in low or 'families' in low):base='تأمین معاش؛ پرداخت هزینهٔ زندگی'
 if w in ['has','have','had'] and 'have + object' in low:base='ساخت سببی have؛ ترتیب دادن که کاری توسط دیگری انجام شود'
 if w=='so':base='آن‌قدر؛ نشان‌دهندهٔ شدت' if re.match(r'\s+(good|cold|proud|easy)',low[end:]) else 'بنابراین؛ نشان‌دهندهٔ نتیجه'
 if w=='so' and low[max(0,start-5):start].strip().endswith('and'):base='همین‌طور؛ در and so did ...'
 if w=='have' and re.match(r'\s+the hard drive',low[end:]):base='سپردن کار به دیگری؛ در have the hard drive restored، ساخت سببی است'
 if w=='boat' and ('missed' in low or 'miss' in low):base='فرصت؛ در اصطلاح miss the boat، نه قایق واقعی'
 if w=='take' and 'class' in low:base='شرکت کردن؛ در take a class'
 if w=='took' and 'car' in low:base='برد؛ خودرو را با خود برد'
 if w=='been':base='جزئی از ساخت زمان کامل یا مجهول؛ معنیِ آن همراه فعل اصلی روشن می‌شود'
 if w=='too' and start>len(text)*.6 and text[end:].strip() in ['.','']:base='همچنین؛ در پایان جمله'
 if w=='one' and re.match(r'\s*-\s*time',low[end:]):base='یک؛ در one-time یعنی یک‌بارمصرف'
 if w=='time' and re.search(r'one-\s*$',low[:start]):base='بار؛ در one-time یعنی یک‌بارمصرف'
 if w=='bill' or w=='bills':base='قبض‌ها یا صورت‌حساب‌ها؛ نه اسکناس' if 'pay' in low else 'قبض‌ها؛ در گزینهٔ مربوط'
 if w=='cover' and 'account' in low:base='تأمین هزینه؛ موجودی حساب برای پرداخت کافی باشد'
 if w=='treats':base='تلقی می‌کند؛ رقم موجودی را پول قابل خرج می‌داند'
 if w=='figure':base='رقمِ نمایش‌داده‌شدهٔ موجودی'
 if w=='judgment':base='قضاوت و تصمیم‌گیری مالیِ آگاهانه'
 if w=='balance' or w=='balances':base='موجودی یا ماندهٔ حساب'
 if w=='front' and 'front runner' not in low:base='جلو'
 if w=='running':base='در حال دویدن؛ در گزینهٔ running horse'
 if w=='while' and 'painting' in low:base='درحالی‌که؛ برای مقایسهٔ علم و هنر'
 if w=='andromeda':base='آندرومدا؛ نام سویهٔ فرضی ذکرشده در متن'
 # Whole-phrase membership, using exact character positions so repeated words may differ.
 for phrase,values in PHRASES:
  if w not in values:continue
  for match in re.finditer(r'\b'+re.escape(phrase).replace(r'\ ',r'\s+')+r'\b',low):
   if match.start()<=start<match.end():base=values[w]
 return base

def choose_example(w,context,meaning):
 if w in ['have','has','to'] and 'باید' in meaning:return 'We have to leave now.','ما باید همین حالا برویم.'
 if w in ['had','to'] and 'مجبور' in meaning:return 'We had to wait.','ما مجبور شدیم منتظر بمانیم.'
 if w in ['has','have','had'] and 'کمکی' in meaning:
  return ({'has':'She has finished her work.','have':'They have finished their work.','had':'She had finished her work.'}[w],{'has':'او کارش را تمام کرده است.','have':'آن‌ها کارشان را تمام کرده‌اند.','had':'او کارش را تمام کرده بود.'}[w])
 if w=='been':return 'The work has been done.','کار انجام شده است.'
 if w in ['have','had'] and 'سببی' in meaning:return 'I had the car repaired.','من ترتیب دادم خودرو را تعمیر کنند.'
 if w=='to':return ('I gave a book to Ali.','من کتابی به علی دادم.') if meaning.startswith('به؛') else ('I want to learn English.','من می‌خواهم انگلیسی یاد بگیرم.')
 if w=='by':return ('The letter was written by Ali.','نامه توسط علی نوشته شد.') if meaning=='توسط' else ('I learn by reading.','من با خواندن یاد می‌گیرم.')
 if w=='like':return ('I like this book.','من این کتاب را دوست دارم.') if meaning.startswith('دوست') else ('Metals like iron conduct heat.','فلزهایی مانند آهن گرما را منتقل می‌کنند.')
 if w=='that':
  if 'اشاره به اسم' in meaning:return 'That book is new.','آن کتاب جدید است.'
  if 'موصولی' in meaning:return 'Read the book that is on the desk.','کتابی را که روی میز است بخوانید.'
  return 'I think that he is right.','من فکر می‌کنم که او درست می‌گوید.'
 if w=='who':return 'The student who called is here.','دانشجویی که تماس گرفت اینجاست.'
 if w=='which':return ('Which book do you want?','کدام کتاب را می‌خواهی؟') if 'کدام' in meaning else ('The book which I read was useful.','کتابی که خواندم مفید بود.')
 if w=='what':return ('I understand what you mean.','من آنچه را منظورت است می‌فهمم.') if 'آنچه' in meaning else ('What is your name?','نام تو چیست؟')
 if w=='medicine':return ('She studies medicine.','او پزشکی می‌خواند.') if 'علم' in meaning else ('Take this medicine.','این دارو را مصرف کنید.')
 if w=='light' and 'نور' in meaning:return 'Plants need light.','گیاهان به نور نیاز دارند.'
 if w=='lives':return 'Many lives were saved.','جان افراد زیادی نجات داده شد.'
 if w=='good' and 'فایده' in meaning:return 'Exercise does you good.','ورزش برایت فایده دارد.'
 if w=='so':return ('It was so cold that we stayed home.','هوا آن‌قدر سرد بود که در خانه ماندیم.') if 'شدت' in meaning else ('It rained, so we stayed home.','باران بارید، بنابراین در خانه ماندیم.')
 if w=='up' and 'دست' in meaning:return 'I gave up smoking.','من سیگار کشیدن را ترک کردم.'
 if w in ['make','makes','made','up'] and 'تشکیل' in meaning:return 'These parts make up the whole.','این بخش‌ها کل را تشکیل می‌دهند.'
 if w=='get' and 'پذیرفته' in meaning:return 'I got the job.','من برای آن شغل پذیرفته شدم.'
 if w=='mean' or w=='means':return "This word means help.",'این واژه یعنی کمک.'
 if w=='meaning' or w=='meanings':return 'This word has two meanings.','این واژه دو معنی دارد.'
 aliases=families[w]
 if w in ['aps','calture','concerb','impresonating','separatly']:aliases={'aps':['apps','app'],'calture':['culture'],'concerb':['concern'],'impresonating':['impersonate'],'separatly':['separately']}[w]
 candidates=[e for e in examples if any(z in e['words'] for z in aliases)]
 assert candidates,w
 contextwords={key(m[0]) for m in TOKEN.finditer(context)}
 # Prefer a brief independent sentence; avoid just showing the solved exam sentence.
 def rank(e):
  overlap=len(contextwords&e['words'])/max(1,len(contextwords|e['words']))
  return (overlap,len(e['en'].split())>25,len(e['en']))
 candidates.sort(key=rank)
 if w=='interest':candidates=[e for e in candidates if 'سود' in e['fa']]
 if w in ['pay','pays','paying'] and 'توجه' in meaning:
  return 'Please pay attention to the lesson.','لطفاً به درس توجه کنید.'
 if w=='cold' and 'سرماخوردگی' in meaning:return 'I need some cold medicine.','من به کمی داروی سرماخوردگی نیاز دارم.'
 if w=='light' and meaning=='چراغ':return 'Please turn off the light.','لطفاً چراغ را خاموش کنید.'
 if w=='support' and 'معاش' in meaning:return 'He works to support his family.','او برای تأمین معاش خانواده‌اش کار می‌کند.'
 if w=='account' and 'لحاظ' in meaning:return 'The price does not account for tax.','قیمت، مالیات را لحاظ نمی‌کند.'
 if w=='dark' or (w=='horse' and 'پیش' in meaning):return 'She was the dark horse in the race.','او فردی بود که برخلاف انتظار در رقابت موفق شد.'
 if w=='material':return 'The teacher gave us new study material.','معلم مطالب درسی جدیدی به ما داد.'
 if w in ['shot','down'] and 'رد' in meaning:return 'The proposal was shot down.','پیشنهاد رد شد.'
 if w=='get' and 'فهم' in meaning:return 'I did not get your point.','من منظورت را نفهمیدم.'
 if w=='take' and 'کلاس' in meaning:return 'I take an English class every week.','من هر هفته یک کلاس انگلیسی می‌گذرانم.'
 return candidates[0]['en'],candidates[0]['fa']

def context_excerpt(text,start,end):
 left=max(text.rfind('.',0,start),text.rfind('!',0,start),text.rfind('?',0,start),text.rfind('\n',0,start))+1
 right=re.search(r'[.!?\n]',text[end:]);right=end+right.start()+1 if right else len(text)
 chunk=text[left:right].strip()
 if len(chunk)<len(text[start:end]):chunk=text[max(0,start-90):min(len(text),end+130)]
 return chunk

def build():
 manifest=[];total=0;questions=0
 for entry in json.loads((ROOT/'data/catalog.json').read_text()):
  if entry['id'].startswith('demo-'):continue
  exam=json.loads((ROOT/entry['file']).read_text());result={};count=0;qcount=0
  authored_path=SOURCE/(entry['id']+'-occurrences.json')
  if authored_path.exists():
   out=json.loads(authored_path.read_text()); assert out['examId']==entry['id']
   english=[q for s in exam['subjects'] if s.get('direction')=='ltr' or 'انگلیسی' in s['title'] for q in s['questions']]
   assert set(out['questions'])=={q['id'] for q in english}
   valid_topics={t['id'] for t in json.loads((SOURCE/'topics.json').read_text())}
   for question in english:
    fields={'text':question['text'],'explanation':question['explanation']}
    fields.update({f'answerGuide.{k}':question['answerGuide'][k] for k in ['translation','sentenceGrammar','focusTitle','testStrategy']})
    for name in ['notes','options','optionExplanations']:
     fields.update({f'{name}.{i}':t for i,t in enumerate(question.get(name,[]))})
    qdata=out['questions'][question['id']]; assert qdata['number']==question['number']
    assert set(fields)==set(qdata['fields'])
    for scope,t in fields.items():
     field=qdata['fields'][scope]; assert field['text']==t
     tokens=matches(t); assert len(tokens)==len(field['words'])
     for m,word in zip(tokens,field['words']):
      assert (word['word'],word['start'],word['end'])==(m[0],m.start(),m.end())
      assert all(word[k] for k in ['common','meaning','example','translation','context','topics'])
      assert set(word['topics'])<=valid_topics
     count+=len(tokens)
   qcount=len(english);path=f'data/english/{entry["id"]}.json'
   (ROOT/path).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
   manifest.append({'examId':entry['id'],'bank':entry['bank'],'title':entry['title'],'year':entry['year'],'file':path,'questions':qcount,'words':count});total+=count;questions+=qcount
   continue
  for subject in exam['subjects']:
   if subject.get('direction')!='ltr' and 'انگلیسی' not in subject['title']:continue
   for question in subject['questions']:
    qcount+=1;fields={'text':question['text'],'explanation':question['explanation']}
    fields.update({f'answerGuide.{field}':question['answerGuide'][field] for field in ['translation','sentenceGrammar','focusTitle','testStrategy'] if question.get('answerGuide')})
    fields.update({f'notes.{i}':t for i,t in enumerate(question.get('notes',[]))})
    fields.update({f'options.{i}':t for i,t in enumerate(question['options'])});fields.update({f'optionExplanations.{i}':t for i,t in enumerate(question['optionExplanations'])})
    qdata={}
    for scope,text in fields.items():
     words=[]
     for m in matches(text):
      word=m[0];w=key(word);assert w in gloss,(entry['id'],question['number'],w)
      sense=meaning(word,scope,text,m,entry['id'],question)
      authored=CONTEXT_OVERRIDES.get(entry['id'],{}).get('entries',{}).get(w)
      if authored:en,fa=authored['example'],authored['translation']
      else:en,fa=choose_example(w,text,sense)
      sense,en,fa=contextual_override(entry['id'],question,scope,text,m,sense,en,fa)
      note=''
      if w in ['concerb','calture','aps','dose']:note='این شکل در منبع آمده است؛ خطای تایپی یا شکل نامعمول آن در معنی توضیح داده شده است.'
      if w=='meed':note='meed واژه‌ای کهن به معنی پاداش است؛ در عبارت meat and meed متن احتمالاً معیوب است و معنی بافتی قطعی ندارد.';sense='در عبارت معیوب meat and meed معنی قطعی قابل تعیین نیست؛ معنی لغوی meed «پاداش» است.'
      if w=='dose':sense='در این گزینه احتمالاً غلط تایپی does است؛ dose به معنی دوز دارو با این جمله سازگار نیست.'
      if w in ['concerb','calture','aps']:sense=gloss[w]
      words.append({'word':word,'start':m.start(),'end':m.end(),'common':gloss[w],'meaning':sense,'example':en,'translation':fa,'context':context_excerpt(text,m.start(),m.end()),**({'note':note} if note else {})})
     qdata[scope]={'text':text,'words':words};count+=len(words)
    result[question['id']]={'number':question['number'],'fields':qdata}
  if not qcount:continue
  out={'version':1,'examId':entry['id'],'bank':entry['bank'],'title':entry['title'],'year':entry['year'],'questions':result};path=f'data/english/{entry["id"]}.json';(ROOT/path).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
  manifest.append({'examId':entry['id'],'bank':entry['bank'],'title':entry['title'],'year':entry['year'],'file':path,'questions':qcount,'words':count});total+=count;questions+=qcount
 (ROOT/'data/english/manifest.json').write_text(json.dumps({'version':1,'exams':manifest},ensure_ascii=False,indent=2)+'\n')
 print(f'{len(manifest)} exams; {questions} questions; {total} separate word occurrences')
if __name__=='__main__':build()
