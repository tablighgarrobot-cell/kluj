import os, asyncio, sqlite3, json, logging
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
TOKEN=os.getenv('BOT_TOKEN',''); OWNER=int(os.getenv('OWNER_ID','0')); CHANNEL=os.getenv('CHANNEL_ID',''); DB=os.getenv('DB_PATH','market.db')
if not TOKEN or not OWNER: raise RuntimeError('BOT_TOKEN و OWNER_ID را تنظیم کنید')
d=sqlite3.connect(DB,check_same_thread=False); d.row_factory=sqlite3.Row
d.execute('PRAGMA busy_timeout=5000')
d.execute('PRAGMA journal_mode=WAL')
d.executescript('''CREATE TABLE IF NOT EXISTS owners(tg INTEGER PRIMARY KEY); CREATE TABLE IF NOT EXISTS teams(id INTEGER PRIMARY KEY, tg INTEGER UNIQUE, name TEXT UNIQUE, active INTEGER DEFAULT 1); CREATE TABLE IF NOT EXISTS pending_teams(name TEXT PRIMARY KEY, username TEXT UNIQUE); CREATE TABLE IF NOT EXISTS deals(id INTEGER PRIMARY KEY, player TEXT, pos TEXT, old INTEGER, new INTEGER, amount INTEGER, duration TEXT, status TEXT, turn INTEGER, proposer INTEGER);'''); 
d.execute('INSERT OR IGNORE INTO owners(tg) VALUES(?)',(OWNER,))
# Pre-register clubs and their manager usernames. Managers are activated when they send /start.
SEED_TEAMS = [
('🇬🇧 منچسترسیتی','PvLoc'),('🇬🇧 لیورپول','SHSPBH_10'),('🇬🇧 آرسنال','HP_AMYT'),('🇬🇧 چلسی','mahanam47'),('🇬🇧 منچستریونایتد','DarkLineDX'),('🇬🇧 تاتنهام','KaDurant'),('🇬🇧 استون ویلا','Liv_41148'),('🇬🇧 نیوکاسل','Arman_arm17'),('🇬🇧 برایتون','mohamadovg'),('🇬🇧 ناتینگهام فارست','SaM5uz'),('🇬🇧 وستهم','AntonyR14'),('🇬🇧 بورنموث','Gojo_7777'),('🇬🇧 برنتفورد','Alone55776'),('🇬🇧 کریستال پالاس','ABTINI654'),('🇬🇧 فولام','armanam17'),('🇬🇧 ولورهمپتون','sadra_citi'),('🇬🇧 اورتون','6886134800'),('🇬🇧 لسترسیتی','Cero_Miedo12'),('🇬🇧 ساوتهمپتون','AmirHossein_Zanjaniii'),('🇬🇧 ایپسویچ تاون','a_Manchester_fan'),
('🇪🇸 رئال مادرید','HA76500o'),('🇪🇸 بارسلونا','parsa_pzz'),('🇪🇸 اتلتیکو مادرید','Sohiisa10'),('🇪🇸 اتلتیک بیلبائو','MehradX7'),('🇪🇸 رئال سوسیداد','Amir_1819A_L'),('🇪🇸 رئال بتیس','Pandagh45'),('🇪🇸 ویارئال','Lathbruki'),('🇪🇸 والنسیا','Mandelorian_09'),('🇪🇸 خیرونا','Mountain_Guardian26'),('🇪🇸 سویا','dirty_justice'),('🇪🇸 سلتاویگو','AMIR_HH_91'),('🇪🇸 اوساسونا','nobody_12455'),('🇪🇸 آلاوس','Naweed84'),('🇪🇸 ختافه','At113k'),('🇪🇸 مایورکا','xTaNoL'),('🇪🇸 رایو وایکانو','Amir_Sh1390'),('🇪🇸 لگانس','Devil_02008'),('🇪🇸 اسپانیول','Amjvc'),('🇪🇸 وایادولید','Callme_sepi'),('🇪🇸 لاس پالماس','SoHeiL_BaRcA'),
('🇮🇹 اینتر','AMIRPIK34'),('🇮🇹 میلان','AMIRKBIRR'),('🇮🇹 یوونتوس','IT1black'),('🇮🇹 ناپولی','KIANHOSINY17'),('🇮🇹 رم','BloodyWarForReVenge'),('🇮🇹 لاتزیو','Gr7mjo'),('🇮🇹 آتالانتا','Ygbm1123'),('🇮🇹 بولونیا','Amirhoseein427'),('🇮🇹 فیورنتینا','SEGMABOY8'),('🇮🇹 تورینو','Mehrad_HZ'),('🇮🇹 جنوا','Z_Wander'),('🇮🇹 مونزا','Amirsam12342678'),('🇮🇹 لچه','AMIRYAMAL100000'),('🇮🇹 اودینزه','KNmadrid'),('🇮🇹 کالیاری','Zel_al_sultaneh_87'),('🇮🇹 پارما','Pofiozhastam'),('🇮🇹 کومو','Pouyan27t'),('🇮🇹 ورونا','POUYA_TUG'),('🇮🇹 پیزا','AMIR_AZ_09'),('🇮🇹 ساسولو','PvHaZhiR'),
('🇩🇪 بایرن مونیخ','Mahdiyarw_rznw3'),('🇩🇪 دورتموند','MR_YELLOW1144'),('🇩🇪 بایرلورکوزن','NAVID_HB021'),('🇩🇪 لایپزیگ','Amir_Yeager1248'),('🇩🇪 اشتوتگارت','aalirez102'),('🇩🇪 مونشن‌گلادباخ','MeAcrisius'),('🇩🇪 وولفسبورگ','Amirrezaforoutan00'),('🇩🇪 فرایبورگ','dash_MeHrSaM'),('🇩🇪 ماینتس','RED_DE7IL'),('🇩🇪 وردربرمن','ARMINO18'),('🇩🇪 یونیون برلین','Ho3einkhorshidvand'),('🇩🇪 هوفنهایم','Gholammasnoei'),('🇩🇪 آگسبورگ','Sami12359'),('🇩🇪 کلن','ABASLOTF27'),('🇩🇪 سنت پائولی','Majid_X10'),
('🇫🇷 پاری‌سن‌ژرمن','Farzam_HD'),('🇫🇷 مارسی','MATIN9023N'),('🇫🇷 موناکو','FC_catalan_arvin'),('🇫🇷 لیون','RADIN_WWA'),('🇫🇷 لیل','Shayan9sh'),('🇫🇷 نیس','Im_100RAM'),('🇫🇷 رن','Rr_Ee_Zz'),('🇫🇷 استراسبورگ','Pouya_PSNK'),('🇫🇷 تولوز','RF11_YL19'),('🇫🇷 نانت','Amirrsam77777777'),('🇫🇷 برست','amir_tooni'),('🇫🇷 اوسر','AE_ibo'),
]
for _team_name, _manager in SEED_TEAMS:
    if _manager.isdigit():
        try: d.execute('INSERT OR IGNORE INTO teams(tg,name) VALUES(?,?)',(int(_manager),_team_name))
        except sqlite3.IntegrityError: pass
    else:
        d.execute('INSERT OR IGNORE INTO pending_teams(name,username) VALUES(?,?)',(_team_name,_manager.lower()))
# Frankfurt's supplied contact is a display name, not a Telegram username/ID; it is intentionally left unassigned.
d.execute('INSERT OR IGNORE INTO pending_teams(name,username) VALUES(?,NULL)',('🇩🇪 فرانکفورت',))
d.commit()
def q(s,a=(),one=False):
 c=d.execute(s,a)
 if c.description is None:
  d.commit()
  return c.rowcount
 r=c.fetchall()
 return (r[0] if r else None) if one else r
def norm_username(value):
 value=(value or '').strip()
 for prefix in ('https://t.me/','http://t.me/','t.me/'):
  if value.lower().startswith(prefix):
   value=value[len(prefix):]
   break
 value=value.split('?',1)[0].strip().strip('/')
 if value.startswith('@'):
  value=value[1:]
 return value.lower()
def valid_username(value):
 return 5 <= len(value) <= 32 and value.replace('_','').isalnum() and value.isascii()
def team(uid): return q('SELECT * FROM teams WHERE tg=? AND active=1',(uid,),True)
def owner(uid): return bool(q('SELECT 1 FROM owners WHERE tg=?',(uid,),True))
def allowed(uid): return owner(uid) or bool(team(uid))
def kb(rows): return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=a,callback_data=b) for a,b in row] for row in rows])
def main_kb(is_owner=False):
 rows=[[KeyboardButton(text='📊 آمار')], [KeyboardButton(text='📝 قرارداد جدید')]]
 return ReplyKeyboardMarkup(keyboard=rows,resize_keyboard=True, input_field_placeholder='از منوی ربات استفاده کنید…')
def admin_kb():
 return ReplyKeyboardMarkup(keyboard=[
  [KeyboardButton(text='➕ افزودن تیم'), KeyboardButton(text='👑 افزودن مالک')],
  [KeyboardButton(text='🗑️ حذف تیم'), KeyboardButton(text='➖ حذف مالک')],
  [KeyboardButton(text='📋 تیم‌ها'), KeyboardButton(text='📑 قراردادها')],
  [KeyboardButton(text='🔙 منوی اصلی')],
 ], resize_keyboard=True, input_field_placeholder='عملیات مدیریت را انتخاب کنید…')
def form(x):
 return f"⚽ <b>قرارداد #{x['id']}</b>\n\n🗣️ نام بازیکن: {x['player']}\n🤝 پست بازیکن: {x['pos']}\n✍️ تیم قبلی: {x['oldname']}\n🤝 تیم جدید: {x['newname']}\n💵 مبلغ: {x['amount']} کا\n📆 مدت قرارداد: {x['duration']}"
def deal(i): return q('SELECT d.*,a.name oldname,a.tg oldtg,b.name newname,b.tg newtg FROM deals d JOIN teams a ON a.id=d.old JOIN teams b ON b.id=d.new WHERE d.id=?',(i,),True)
class S(StatesGroup): bulkteams=State(); uid=State(); name=State(); ownerid=State(); ownerremove=State(); remteamid=State(); source=State(); player=State(); pos=State(); dest=State(); amount=State(); duration=State(); edit=State(); swapname=State(); swapcash=State()
async def main():
 bot=Bot(TOKEN,default=DefaultBotProperties(parse_mode=ParseMode.HTML)); dp=Dispatcher()
 @dp.errors()
 async def on_error(event):
  logging.exception('Unhandled Telegram update error', exc_info=event.exception)
  return True
 async def send(uid,text,markup=None):
  try: await bot.send_message(uid,text,reply_markup=markup)
  except Exception:
   logging.exception('Failed to send Telegram message to %s', uid)
 async def channel(text):
  if CHANNEL:
   try: await bot.send_message(CHANNEL,text)
   except Exception:
    logging.exception('Failed to send channel announcement')
 async def toturn(i):
  x=deal(i)
  markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=f'✅ تأیید قرارداد #{i}'),KeyboardButton(text=f'❌ لغو قرارداد #{i}')],[KeyboardButton(text=f'✏️ ویرایش مبلغ #{i}'),KeyboardButton(text=f'🤝 طاق بازیکن #{i}')]],resize_keyboard=True,input_field_placeholder='یکی از گزینه‌ها را انتخاب کنید…')
  await send(x['turn'], '📩 پیشنهاد قرارداد برای بررسی شماست!\n\n'+form(x),markup)
 @dp.message(CommandStart())
 async def start(m: Message, s: FSMContext):
  await s.clear()
  uid=m.from_user.id
  if not allowed(uid) and m.from_user.username:
   pending=q('SELECT name FROM pending_teams WHERE lower(username)=lower(?)',(m.from_user.username,),True)
   if pending:
    try:
     q('INSERT INTO teams(tg,name) VALUES(?,?)',(uid,pending['name']))
     q('DELETE FROM pending_teams WHERE lower(username)=lower(?)',(m.from_user.username,))
     await m.answer(f'✅ ثبت‌نام شما به‌عنوان مدیر تیم «{pending["name"]}» تکمیل شد.\n⚽ اکنون می‌توانید قراردادهای تیم خود را ثبت و پیگیری کنید.',reply_markup=main_kb(False))
    except sqlite3.IntegrityError:
     await m.answer('⚠️ ثبت خودکار انجام نشد؛ ⚠️ این شناسه یا نام تیم پیش‌تر در سامانه ثبت شده است. لطفاً با مالک ربات تماس بگیرید.',reply_markup=main_kb(False))
    return
  if not allowed(uid): return await m.answer('⛔️ ⛔️ دسترسی شما در سامانه ثبت نشده است. لطفاً برای بررسی و دریافت دسترسی با مالک ربات تماس بگیرید.',reply_markup=main_kb(False))
  await m.answer('⚽ به بازار نقل‌وانتقالات خوش آمدید.\n⚽️ لطفاً یکی از گزینه‌های موجود در منوی ربات را انتخاب فرمایید.',reply_markup=main_kb(owner(uid)))
 @dp.message(Command('admin'))
 async def admin_command(m: Message, s: FSMContext):
  await s.clear()
  if not owner(m.from_user.id):
   return await m.answer('⛔️ شما مجاز به دسترسی به پنل مدیریت نیستید. این بخش صرفاً برای مالکین ربات در دسترس است.',reply_markup=main_kb(False))
  await m.answer('👑 پنل مدیریت\n📌 لطفاً یکی از گزینه‌های صفحه‌کلید را انتخاب فرمایید.',reply_markup=admin_kb())
 @dp.message(F.text=='🚀 شروع')
 async def menu_start(m: Message):
  if not allowed(m.from_user.id): return await m.answer('⛔️ دسترسی شما ثبت نشده است.')
  await m.answer('⚽ 📌 لطفاً عملیات موردنظر را از فهرست زیر انتخاب فرمایید.',reply_markup=main_kb(owner(m.from_user.id)))
 @dp.message(F.text=='📊 آمار')
 async def menu_stats(m: Message):
  if not allowed(m.from_user.id): return await m.answer('⛔️ دسترسی شما ثبت نشده است.')
  await m.answer(f"📊 تیم‌ها: {q('SELECT COUNT(*) n FROM teams WHERE active=1',one=True)['n']}\n🤝 قراردادهای نهایی: {q('SELECT COUNT(*) n FROM deals WHERE status=\"completed\"',one=True)['n']}")
 @dp.message(Command('id'))
 async def getid(m: Message):
  if owner(m.from_user.id): await m.answer(f'👑 آیدی عددی مالک: <code>{m.from_user.id}</code>')
  else: await m.answer('این دستور مخصوص مالک ربات است.')
 @dp.callback_query(F.data=='adm:addteam')
 async def adm_addteam(c: CallbackQuery, s: FSMContext):
  if not owner(c.from_user.id): return await c.answer('⛔️ دسترسی به این بخش صرفاً برای مالکین ربات امکان‌پذیر است.',show_alert=True)
  await s.clear()
  await s.set_state(S.bulkteams)
  await c.message.answer('🏟️ لطفاً هر تیم را در یک خط وارد کنید:\nنام تیم: آیدی عددی مدیر\nیا نام تیم: @username\n\nنمونه:\nرئال مادرید: 123456789\nبارسلونا: @ExampleUser\n\nاگر یوزرنیم وارد کنید، مدیر باید یک‌بار ربات را /start کند تا شناسه عددی او ثبت شود. آیدی عددی مستقیماً ثبت می‌شود.')
  await c.answer()
 @dp.message(F.text=='📝 قرارداد جدید')
 @dp.message(Command('newcontract'))
 async def new(m: Message, s: FSMContext):
  await s.clear()
  t=team(m.from_user.id)
  if t:
   old_id=t['id']
  elif owner(m.from_user.id):
   teams=q('SELECT id,name FROM teams WHERE active=1 ORDER BY name')
   if not teams:
    return await m.answer('⚠️ هنوز تیم فعالی ثبت نشده است. ابتدا از پنل مدیریت، تیم‌ها را ثبت کنید.',reply_markup=admin_kb())
   await s.set_state(S.source)
   return await m.answer('👑 برای ثبت قرارداد توسط مالک، ابتدا تیم مبدأ را انتخاب کنید:',reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text='🏟️ '+x['name'])] for x in teams],resize_keyboard=True))
  else:
   return await m.answer('⛔️ برای ثبت قرارداد، حساب شما باید به‌عنوان مدیر یک تیم فعال ثبت شده باشد.')
  destinations=q('SELECT id FROM teams WHERE active=1 AND id<>?',(old_id,))
  if not destinations:return await m.answer('⚠️ برای ثبت قرارداد، دست‌کم یک تیم مقصد فعال باید در سامانه وجود داشته باشد.')
  await s.update_data(old=old_id); await s.set_state(S.player); await m.answer('🗣️ لطفاً نام بازیکن موردنظر را وارد فرمایید:')
 @dp.message(S.source)
 async def choose_source(m: Message, s: FSMContext):
  name=(m.text or '').removeprefix('🏟️ ').strip()
  selected=q('SELECT id FROM teams WHERE name=? AND active=1',(name,),True)
  if not selected:
   return await m.answer('⚠️ لطفاً تیم مبدأ را از فهرست نمایش‌داده‌شده انتخاب کنید.')
  destinations=q('SELECT id FROM teams WHERE active=1 AND id<>?',(selected['id'],))
  if not destinations:
   await s.clear()
   return await m.answer('⚠️ تیم مقصد فعالی وجود ندارد؛ ابتدا تیم دیگری ثبت کنید.',reply_markup=admin_kb())
  await s.update_data(old=selected['id']); await s.set_state(S.player)
  await m.answer('🗣️ لطفاً نام بازیکن موردنظر را وارد فرمایید:',reply_markup=admin_kb())
 @dp.message(F.text=='➕ افزودن تیم')
 @dp.message(Command('addteam'))
 async def admin_addteam_button(m: Message, s: FSMContext):
  if not owner(m.from_user.id):
   return await m.answer('⛔️ دسترسی به این عملیات صرفاً برای مالکین ربات امکان‌پذیر است.')
  await s.clear()
  await s.set_state(S.bulkteams)
  await m.answer('🏟️ لطفاً هر تیم را در یک خط وارد کنید:\nنام تیم: آیدی عددی مدیر\nیا نام تیم: @username\n\nنمونه:\nرئال مادرید: 123456789\nبارسلونا: @ExampleUser\n\nبرای ثبت با یوزرنیم، مدیر باید یک‌بار /start را بزند.')
 @dp.message(F.text=='👑 افزودن مالک')
 @dp.message(Command('addowner'))
 async def admin_addowner_button(m: Message, s: FSMContext):
  if not owner(m.from_user.id):
   return await m.answer('⛔️ دسترسی به این عملیات صرفاً برای مالکین ربات امکان‌پذیر است.')
  await s.clear()
  await s.set_state(S.ownerid)
  await m.answer('👑 لطفاً آیدی عددی مالک جدید را ارسال فرمایید:')
 @dp.message(F.text=='🔙 منوی اصلی')
 async def admin_back_button(m: Message, s: FSMContext):
  await s.clear()
  if not allowed(m.from_user.id):
   return await m.answer('⛔️ دسترسی شما ثبت نشده است.')
  await m.answer('⚽ به منوی اصلی بازگشتید.', reply_markup=main_kb(owner(m.from_user.id)))
 @dp.message(F.text=='📋 تیم‌ها')
 async def admin_teams_button(m: Message):
  if not owner(m.from_user.id):
   return await m.answer('⛔️ دسترسی به این بخش صرفاً برای مالکین ربات امکان‌پذیر است.')
  rows=q('SELECT * FROM teams WHERE active=1')
  await m.answer('🏟️ تیم‌های ثبت‌شده\n'+('\n'.join(f"{x['name']} — <code>{x['tg']}</code>" for x in rows) or '📋 هیچ تیم فعالی ثبت نشده است.'))
 @dp.message(F.text=='📑 قراردادها')
 async def admin_deals_button(m: Message):
  if not owner(m.from_user.id):
   return await m.answer('⛔️ دسترسی به این بخش صرفاً برای مالکین ربات امکان‌پذیر است.')
  rows=q('SELECT * FROM deals ORDER BY id DESC LIMIT 20')
  await m.answer('📑 قراردادهای اخیر\n'+('\n'.join(f"#{x['id']} {x['player']} — {x['status']}" for x in rows) or '📑 قراردادی ثبت نشده است.'))
 @dp.message(F.text=='🗑️ حذف تیم')
 async def admin_remove_team_button(m: Message, s: FSMContext):
  if not owner(m.from_user.id):
   return await m.answer('⛔️ دسترسی به این بخش صرفاً برای مالکین ربات امکان‌پذیر است.')
  rows=q('SELECT * FROM teams WHERE active=1')
  if not rows:
   return await m.answer('📋 هیچ تیم فعالی برای حذف وجود ندارد.')
  await s.clear()
  await s.set_state(S.remteamid)
  await m.answer('🗑️ لطفاً آیدی عددی مدیر تیمی را که می‌خواهید غیرفعال شود ارسال کنید:')
 @dp.message(F.text=='➖ حذف مالک')
 async def admin_remove_owner_button(m: Message, s: FSMContext):
  if not owner(m.from_user.id):
   return await m.answer('⛔️ دسترسی به این بخش صرفاً برای مالکین ربات امکان‌پذیر است.')
  rows=q('SELECT tg FROM owners WHERE tg<>?',(OWNER,))
  if not rows:
   return await m.answer('📋 مالک دیگری برای حذف ثبت نشده است.')
  await s.clear()
  await s.set_state(S.ownerremove)
  await m.answer('👑 آیدی عددی مالک موردنظر برای حذف را ارسال کنید:\n'+'\n'.join(str(r['tg']) for r in rows))
 @dp.message(S.bulkteams)
 async def bulkteams(m: Message, s: FSMContext):
  if not owner(m.from_user.id):
   await s.clear()
   return await m.answer('⛔️ دسترسی این عملیات فقط برای مالک ربات است.')
  lines=(m.text or '').splitlines(); added=[]; pending=[]; rejected=[]; bad=[]
  for line in lines:
   line=line.strip()
   if not line: continue
   if ':' not in line:
    bad.append(line); continue
   name, external_id=line.split(':',1)
   name=name.strip(); external_id=external_id.strip()
   if not name or len(name)>80 or not external_id:
    bad.append(line); continue
   try:
    if external_id.isdigit() and int(external_id)>0:
     q('INSERT INTO teams(tg,name) VALUES(?,?)',(int(external_id),name))
     added.append(f'{name} — آیدی {external_id}')
    else:
     username=norm_username(external_id)
     if not valid_username(username):
      bad.append(line); continue
     q('INSERT INTO pending_teams(name,username) VALUES(?,?)',(name,username))
     pending.append(f'{name} — @{username}')
   except sqlite3.IntegrityError:
    rejected.append(f'{name} — {external_id}')
  await s.clear()
  parts=[]
  if added: parts.append('✅ تیم‌های ثبت‌شده با آیدی عددی:\n'+'\n'.join(added))
  if pending: parts.append('⏳ تیم‌های در انتظار شروع مدیر:\n'+'\n'.join(pending)+'\nمدیر باید با همان حساب کاربری یک‌بار /start را بزند.')
  if rejected: parts.append('⚠️ موارد تکراری یا از قبل ثبت‌شده:\n'+'\n'.join(rejected))
  if bad: parts.append('❗ خطوط نامعتبر:\n'+'\n'.join(bad))
  if not parts: parts=['⚠️ هیچ تیمی ثبت نشد. قالب را به‌شکل «نام تیم: آیدی عددی یا @username» ارسال کنید.']
  await m.answer('\n\n'.join(parts))
 @dp.message(S.remteamid)
 async def remove_team_by_id(m: Message, s: FSMContext):
  if not owner(m.from_user.id):
   await s.clear()
   return await m.answer('⛔️ این عملیات فقط برای مالک ربات مجاز است.')
  value=(m.text or '').strip()
  if not value.isdigit() or int(value)<=0:
   return await m.answer('⚠️ لطفاً آیدی عددی معتبر ارسال کنید.')
  changed=q('UPDATE teams SET active=0 WHERE tg=? AND active=1',(int(value),))
  await s.clear()
  await m.answer('✅ تیم با موفقیت غیرفعال شد.' if changed else '⚠️ تیم فعالی با این آیدی پیدا نشد.',reply_markup=admin_kb())
 @dp.message(S.ownerremove)
 async def remove_owner_by_id(m: Message, s: FSMContext):
  if not owner(m.from_user.id):
   await s.clear()
   return await m.answer('⛔️ این عملیات فقط برای مالکین ربات مجاز است.')
  value=(m.text or '').strip()
  if not value.isdigit() or int(value)<=0:
   return await m.answer('⚠️ لطفاً آیدی عددی معتبر ارسال کنید.')
  target=int(value)
  if target==OWNER:
   return await m.answer('🔒 امکان حذف مالک اصلی ربات وجود ندارد.')
  changed=q('DELETE FROM owners WHERE tg=?',(target,))
  await s.clear()
  await m.answer('✅ دسترسی مالک با موفقیت لغو شد.' if changed else '⚠️ این آیدی در فهرست مالکان وجود ندارد.',reply_markup=admin_kb())
 @dp.message(S.uid)
 async def uid(m: Message, s: FSMContext):
  if not owner(m.from_user.id): return
  if not (m.text or '').isdigit() or int(m.text)<=0: return await m.answer('⚠️ لطفاً یک شناسهٔ عددی معتبر و بزرگ‌تر از صفر ارسال فرمایید.')
  await s.update_data(uid=int(m.text)); await s.set_state(S.name); await m.answer('🏟️ 🏟️ لطفاً نام تیم را ارسال فرمایید:')
 @dp.message(S.name)
 async def name(m: Message, s: FSMContext):
  if not owner(m.from_user.id): return
  z=await s.get_data(); n=(m.text or '').strip()
  if not n or len(n)>80: return await m.answer('⚠️ نام تیم معتبر نیست؛ لطفاً نامی با حداکثر ۸۰ نویسه وارد فرمایید.')
  try:
   q('INSERT INTO teams(tg,name) VALUES(?,?)',(z['uid'],n)); await m.answer('✅ ✅ تیم با موفقیت در سامانه ثبت شد.'); await send(z['uid'],f'🎉 شما مدیر تیم «{n}» شدید. بازار نقل‌وانتقالات منتظر شماست ⚽')
  except: await m.answer('⚠️ ⚠️ این شناسه یا نام تیم پیش‌تر در سامانه ثبت شده است.')
  await s.clear()
 @dp.callback_query(F.data=='adm:addowner')
 async def adm_addowner(c: CallbackQuery, s: FSMContext):
  if not owner(c.from_user.id): return await c.answer('⛔️ شما مجاز به استفاده از این بخش نیستید.',show_alert=True)
  await s.clear()
  await s.set_state(S.ownerid); await c.message.answer('👑 آیدی عددی 👑 لطفاً شناسهٔ عددی مالک جدید را ارسال فرمایید:'); await c.answer()
 @dp.message(S.ownerid)
 async def ownerid(m: Message, s: FSMContext):
  if not owner(m.from_user.id): return
  v=(m.text or '').strip()
  if not v.isdigit() or int(v)<=0:return await m.answer('⚠️ شناسهٔ واردشده معتبر نیست؛ لطفاً یک عدد مثبت ارسال فرمایید.')
  target=int(v)
  if owner(target):
   await s.clear()
   return await m.answer('ℹ️ این حساب از قبل مالک ربات است.')
  q('INSERT INTO owners(tg) VALUES(?)',(target,)); await s.clear(); await m.answer('✅ مالک جدید با موفقیت ثبت شد.')
  await send(target,'👑 دسترسی مالکیت ربات برای شما فعال شد.')
 @dp.callback_query(F.data=='adm:removeowner')
 async def adm_removeowner(c: CallbackQuery):
  if not owner(c.from_user.id): return await c.answer('⛔️ دسترسی به این بخش صرفاً برای مالکین ربات امکان‌پذیر است.',show_alert=True)
  rows=q('SELECT tg FROM owners WHERE tg<>?',(OWNER,))
  if not rows: return await c.answer('📋 مالک دیگری برای حذف در سامانه ثبت نشده است.',show_alert=True)
  await c.message.answer('👑 مالک موردنظر را برای حذف انتخاب فرمایید:',reply_markup=kb([[(str(r['tg']),'adm:owner-del:'+str(r['tg']))] for r in rows]))
  await c.answer()
 @dp.callback_query(F.data.startswith('adm:owner-del:'))
 async def adm_owner_del(c: CallbackQuery):
  if not owner(c.from_user.id): return await c.answer('⛔️ دسترسی به این بخش صرفاً برای مالکین ربات امکان‌پذیر است.',show_alert=True)
  target=int(c.data.rsplit(':',1)[1])
  if target==OWNER: return await c.answer('🔒 امکان حذف مالک اصلی ربات وجود ندارد.',show_alert=True)
  q('DELETE FROM owners WHERE tg=?',(target,))
  await c.message.answer('✅ ✅ دسترسی مالک انتخاب‌شده با موفقیت لغو شد.')
  await c.answer()
 @dp.callback_query(F.data=='adm:teams')
 async def adm_teams(c: CallbackQuery):
  if not owner(c.from_user.id):return await c.answer('⛔️ شما مجاز به استفاده از این بخش نیستید.',show_alert=True)
  rows=q('SELECT * FROM teams WHERE active=1')
  await c.message.answer('🏟️ تیم‌های ثبت‌شده\n'+('\n'.join(f"{x['name']} — <code>{x['tg']}</code>" for x in rows) or '📋 در حال حاضر هیچ تیمی در سامانه ثبت نشده است.'))
  await c.answer()
 @dp.callback_query(F.data=='adm:remteam')
 async def adm_remteam(c: CallbackQuery):
  if not owner(c.from_user.id):return await c.answer('⛔️ شما مجاز به استفاده از این بخش نیستید.',show_alert=True)
  rows=q('SELECT * FROM teams WHERE active=1')
  if not rows:return await c.answer('📋 در حال حاضر هیچ تیمی در سامانه ثبت نشده است.',show_alert=True)
  await c.message.answer('🗑️ 🗑️ لطفاً تیم موردنظر برای غیرفعال‌سازی را انتخاب فرمایید:',reply_markup=kb([[(x['name'],'adm:del:'+str(x['tg']))] for x in rows])); await c.answer()
 @dp.callback_query(F.data.startswith('adm:del:'))
 async def adm_delteam(c: CallbackQuery):
  if not owner(c.from_user.id):return await c.answer('⛔️ شما مجاز به استفاده از این بخش نیستید.',show_alert=True)
  tid=int(c.data.rsplit(':',1)[1]); q('UPDATE teams SET active=0 WHERE tg=?',(tid,)); await c.message.answer('🗑️ ✅ وضعیت تیم با موفقیت به غیرفعال تغییر یافت.'); await c.answer()
 @dp.callback_query(F.data=='adm:deals')
 async def adm_deals(c: CallbackQuery):
  if not owner(c.from_user.id):return await c.answer('⛔️ شما مجاز به استفاده از این بخش نیستید.',show_alert=True)
  rows=q('SELECT * FROM deals ORDER BY id DESC LIMIT 20')
  await c.message.answer('📑 قراردادهای اخیر\n'+('\n'.join(f"#{x['id']} {x['player']} — {x['status']}" for x in rows) or '📑 در حال حاضر قراردادی ثبت نشده است.')); await c.answer()
 @dp.message(S.player)
 async def player(m: Message, s: FSMContext):
  value=(m.text or '').strip()
  if not value or len(value)>100:return await m.answer('⚠️ نام بازیکن باید بین ۱ تا ۱۰۰ نویسه باشد.')
  await s.update_data(player=value); await s.set_state(S.pos); await m.answer('🤝 ⚽️ لطفاً پست تخصصی بازیکن را وارد فرمایید:')
 @dp.message(S.pos)
 async def pos(m: Message, s: FSMContext):
  pos=(m.text or '').strip()
  if not pos or len(pos)>80:return await m.answer('⚠️ پست بازیکن معتبر نیست؛ لطفاً حداکثر ۸۰ نویسه وارد کنید.')
  await s.update_data(pos=pos); z=await s.get_data(); ts=q('SELECT * FROM teams WHERE active=1 AND id<>?',(z['old'],))
  if not ts:
   await s.clear(); return await m.answer('⚠️ تیم مقصد فعالی وجود ندارد؛ عملیات لغو شد.',reply_markup=main_kb())
  await s.set_state(S.dest); await m.answer('🏟️ لطفاً تیم مقصد را از کیبورد انتخاب فرمایید:',reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text='🏟️ '+t['name'])] for t in ts],resize_keyboard=True))
 @dp.message(S.dest)
 async def dest(m: Message, s: FSMContext):
  if not team(m.from_user.id):return await m.answer('⛔️ دسترسی مجاز نیست.')
  name=(m.text or '').removeprefix('🏟️ ').strip(); t=q('SELECT * FROM teams WHERE name=? AND active=1',(name,),True)
  if not t:return await m.answer('⚠️ لطفاً یکی از تیم‌های نمایش‌داده‌شده در صفحه‌کلید را انتخاب فرمایید.')
  await s.update_data(new=int(t['id'])); await s.set_state(S.amount); await m.answer('💵 لطفاً مبلغ را به عدد وارد فرمایید (مثلاً 10000):')
 @dp.message(S.amount)
 async def amount(m: Message, s: FSMContext):
  v=(m.text or '').replace(',','').strip()
  if not v.isdigit():return await m.answer('⚠️ لطفاً مبلغ قرارداد را فقط به‌صورت عدد وارد فرمایید؛ برای مثال: 10000')
  await s.update_data(amount=int(v)); await s.set_state(S.duration); await m.answer('📆 📆 لطفاً مدت‌زمان قرارداد را وارد فرمایید:')
 @dp.message(S.duration)
 async def duration(m: Message, s: FSMContext):
  z=await s.get_data(); old=q('SELECT * FROM teams WHERE id=? AND active=1',(z.get('old'),),True); new=q('SELECT * FROM teams WHERE id=? AND active=1',(z.get('new'),),True)
  duration=(m.text or '').strip()
  if not old or not new or not duration or len(duration)>80:
   await s.clear(); return await m.answer('⚠️ اطلاعات تیم یا مدت قرارداد معتبر نیست؛ لطفاً فرایند ثبت قرارداد را دوباره آغاز کنید.',reply_markup=main_kb())
  cur=d.execute('INSERT INTO deals(player,pos,old,new,amount,duration,status,turn,proposer) VALUES(?,?,?,?,?,?,?,?,?)',(z['player'],z['pos'],z['old'],z['new'],z['amount'],duration,'pending',new['tg'],m.from_user.id)); d.commit(); i=cur.lastrowid; await s.clear(); await m.answer('✅ پیشنهاد قرارداد ثبت شد و برای تیم مقصد ارسال می‌شود.',reply_markup=main_kb()); await toturn(i)
 @dp.message(F.text.regexp(r'^✅ تأیید قرارداد #\d+$'))
 async def ok(m: Message):
  i=int(m.text.rsplit('#',1)[1]); x=deal(i)
  if not x or x['turn']!=m.from_user.id:return await m.answer('⛔️ ⛔️ این قرارداد برای بررسی به حساب کاربری شما ارجاع نشده است.')
  if x['status'] in ('pending','counter'):
   q('UPDATE deals SET status="confirming",turn=? WHERE id=?',(x['proposer'],i)); await send(x['proposer'],'🤝 طرف مقابل پیشنهاد را پذیرفت؛ لطفاً تأیید نهایی فرمایید:\n\n'+form(x),ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=f'✅ نهایی‌سازی قرارداد #{i}'),KeyboardButton(text=f'❌ لغو قرارداد #{i}')]],resize_keyboard=True))
  else: return await m.answer('⚠️ وضعیت این قرارداد امکان تأیید ندارد.')
  await m.answer('✅ تأیید شما ثبت شد.')
 @dp.message(F.text.regexp(r'^✅ نهایی‌سازی قرارداد #\d+$'))
 async def final(m: Message):
  i=int(m.text.rsplit('#',1)[1]); x=deal(i)
  if not x or x['turn']!=m.from_user.id or x['status']!='confirming':return await m.answer('⛔️ ⚠️ این قرارداد در حال حاضر در انتظار تأیید نهایی شما قرار ندارد.')
  q('UPDATE deals SET status="completed" WHERE id=?',(i,)); await channel('🎉 <b>قرارداد نهایی شد!</b>\n\n'+form(x)); await send(x['oldtg'],'🎉 قرارداد نهایی شد!\n'+form(x)); await send(x['newtg'],'🎉 قرارداد نهایی شد!\n'+form(x)); await m.answer('✅ قرارداد نهایی شد.')
 @dp.message(F.text.regexp(r'^❌ لغو قرارداد #\d+$'))
 async def cancel(m: Message):
  i=int(m.text.rsplit('#',1)[1]); x=deal(i)
  if not x or (m.from_user.id not in (x['oldtg'],x['newtg']) and not owner(m.from_user.id)) or x['status'] in ('completed','cancelled'):return await m.answer('⛔️ ⛔️ امکان لغو این قرارداد برای حساب کاربری شما وجود ندارد.')
  q('UPDATE deals SET status="cancelled" WHERE id=?',(i,)); await channel(f'❌ قرارداد شماره {i} لغو شد.\n🗣️ بازیکن: {x["player"]}\n✍️ تیم قبلی: {x["oldname"]}\n🤝 تیم جدید: {x["newname"]}\n💵 مبلغ: {x["amount"]} کا'); await send(x['oldtg'],f'❌ قرارداد #{i} لغو شد'); await send(x['newtg'],f'❌ قرارداد #{i} لغو شد'); await m.answer('✅ لغو قرارداد ثبت شد.')
 @dp.message(F.text.regexp(r'^✏️ ویرایش مبلغ #\d+$'))
 async def edit(m: Message, s: FSMContext):
  i=int(m.text.rsplit('#',1)[1]); x=deal(i)
  if not x or x['turn']!=m.from_user.id:return await m.answer('⛔️ ⛔️ این پیشنهاد برای حساب کاربری شما ثبت نشده است.')
  await s.update_data(i=i); await s.set_state(S.edit); await m.answer('✏️ لطفاً مبلغ جدید را فقط به عدد وارد فرمایید:')
 @dp.message(S.edit)
 async def editval(m: Message, s: FSMContext):
  v=(m.text or '').replace(',','').strip(); z=await s.get_data(); x=deal(z['i'])
  if not v.isdigit() or not x or x['turn']!=m.from_user.id:return await m.answer('⚠️ مبلغ نامعتبر است یا دسترسی لازم را ندارید.')
  other=x['oldtg'] if m.from_user.id==x['newtg'] else x['newtg']; q('UPDATE deals SET amount=?,status="counter",turn=? WHERE id=?',(int(v),other,z['i'])); await s.clear(); await m.answer('✏️ مبلغ اصلاح شد و برای طرف مقابل ارسال گردید.'); await toturn(z['i'])
 @dp.message(F.text.regexp(r'^🤝 طاق بازیکن #\d+$'))
 async def swap(m: Message, s: FSMContext):
  i=int(m.text.rsplit('#',1)[1]); x=deal(i)
  if not x or x['turn']!=m.from_user.id:return await m.answer('⛔️ ⛔️ این پیشنهاد برای حساب کاربری شما ثبت نشده است.')
  await s.update_data(i=i); await s.set_state(S.swapname); await m.answer('🤝 لطفاً نام بازیکن پیشنهادی برای طاق را وارد فرمایید:')
 @dp.message(S.swapname)
 async def swapname(m: Message, s: FSMContext): await s.update_data(swap=(m.text or '').strip()); await s.set_state(S.swapcash); await m.answer('💵 مبلغ اضافه را به عدد وارد فرمایید؛ بدون مبلغ، عدد 0 را ارسال کنید:')
 @dp.message(S.swapcash)
 async def swapcash(m: Message, s: FSMContext):
  v=(m.text or '').strip(); z=await s.get_data(); x=deal(z['i'])
  if not v.isdigit() or not x or x['turn']!=m.from_user.id:return await m.answer('⚠️ لطفاً مبلغ را به‌صورت عدد وارد فرمایید.')
  other=x['oldtg'] if m.from_user.id==x['newtg'] else x['newtg']; q('UPDATE deals SET player=?,pos=?,amount=?,status="counter",turn=? WHERE id=?',(x['player']+' ↔ '+z['swap'],'طاق بازیکن',int(v),other,z['i'])); await s.clear(); await m.answer('🤝 پیشنهاد طاق برای طرف مقابل ارسال شد.'); await toturn(z['i'])
 @dp.callback_query(F.data=='stats')
 async def stats(c: CallbackQuery):
  if not allowed(c.from_user.id):return await c.answer('⛔️ شما مجاز به استفاده از این بخش نیستید.',show_alert=True)
  await c.message.answer(f"📊 تیم‌ها: {q('SELECT COUNT(*) n FROM teams WHERE active=1',one=True)['n']}\n🤝 قراردادهای نهایی: {q('SELECT COUNT(*) n FROM deals WHERE status=\"completed\"',one=True)['n']}"); await c.answer()
 @dp.message(Command('cancel'))
 async def cancel_flow(m: Message, s: FSMContext):
  await s.clear()
  await m.answer('✅ عملیات جاری لغو شد.', reply_markup=main_kb())
 @dp.message()
 async def fallback(m: Message):
  if not allowed(m.from_user.id):return await m.answer('⛔ دسترسی شما ثبت نشده است.')
  await m.answer('⚽️ لطفاً از منوی ربات استفاده فرمایید.')
 app=web.Application(); app.router.add_get('/',lambda r:web.Response(text='OK')); app.router.add_get('/health',lambda r:web.Response(text='OK')); runner=web.AppRunner(app); await runner.setup(); await web.TCPSite(runner,'0.0.0.0',int(os.getenv('PORT','10000'))).start(); await bot.delete_webhook(drop_pending_updates=False)
 logging.info('Starting Telegram polling; registered update types: %s', dp.resolve_used_update_types())
 await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
if __name__=='__main__': asyncio.run(main())
