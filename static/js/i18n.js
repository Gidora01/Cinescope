// English <-> Mongolian switch. The choice is saved in localStorage so it stays
// the same on every page. Movie data (titles, stories, reviews) is not translated.
const MN = {
  // navigation & footer
  'Skip to content': 'Агуулга руу шилжих',
  'Discover': 'Нүүр',
  'Browse films': 'Кино үзэх',
  'Film spotlight': 'Онцлох кино',
  'Write a review': 'Сэтгэгдэл бичих',
  'My watchlist': 'Миний жагсаалт',
  'Pages': 'Хуудсууд',
  'Sign out': 'Гарах',
  'Sign in': 'Нэвтрэх',
  'Join Frame ↗': 'Бүртгүүлэх ↗',
  'For the love of the frame.': 'Кинонд дурлагсдад зориулав.',
  'Explore all pages ↗': 'Бүх хуудсыг үзэх ↗',
  'Discover. Watch. Share.': 'Нээ. Үз. Хуваалц.',
  // home
  'IN THE SPOTLIGHT': 'ОНЦЛОХ',
  'Great stories stay with you.': 'Гайхалтай түүх үргэлж сэтгэлд үлддэг.',
  '/ 10 editorial': '/ 10 редакцийн үнэлгээ',
  'min': 'мин',
  'Explore film': 'Кино үзэх',
  'Explore film ↗': 'Кино үзэх ↗',
  'Find your next favorite': 'Дараагийн дуртай киногоо ол',
  'THE FRAME SELECTION': 'FRAME-ИЙН СОНГОЛТ',
  'A different perspective.': 'Өөр өнцгөөс.',
  'THE CONVERSATION STARTS HERE': 'ЯРИА ЭНДЭЭС ЭХЭЛНЭ',
  'Trending now': 'Одоо эрэлттэй',
  'All films ↗': 'Бүх кино ↗',
  'No films yet. Run the seed command to start exploring.': 'Одоогоор кино алга. Seed командыг ажиллуулна уу.',
  'WORTH EVERY MINUTE': 'МИНУТ БҮР НЬ ҮНЭ ЦЭНЭТЭЙ',
  'Top rated': 'Өндөр үнэлгээтэй',
  'Explore the collection ↗': 'Цуглуулгыг үзэх ↗',
  '★ Scores on film cards are editorial scores. Community ratings appear on each film page.':
    '★ Картан дээрх оноо нь редакцийн үнэлгээ. Хэрэглэгчдийн үнэлгээ кино бүрийн хуудсанд бий.',
  'Recent reviews': 'Сүүлийн сэтгэгдлүүд',
  'A great film deserves a conversation. Open a film and be the first to review it.':
    'Сайн кино яриа өрнүүлэх ёстой. Кино нээгээд анхны сэтгэгдлийг бичээрэй.',
  'Editorial score': 'Редакцийн үнэлгээ',
  // browse
  'YOUR NEXT GREAT WATCH': 'ДАРААГИЙН ГАЙХАЛТАЙ КИНО',
  'The film collection': 'Киноны цуглуулга',
  'Different worlds. Unforgettable stories. Find one that speaks to you.':
    'Өөр ертөнц. Мартагдашгүй түүх. Өөрт тань тохирохыг олоорой.',
  'Search films': 'Кино хайх',
  'Genre': 'Төрөл',
  'All genres': 'Бүх төрөл',
  'Find films ↗': 'Хайх ↗',
  'Reset': 'Цэвэрлэх',
  'Filter these results': 'Үр дүнг шүүх',
  'No films match your search. Try another title or genre.': 'Хайлтад тохирох кино олдсонгүй. Өөр нэр эсвэл төрөл оролдоно уу.',
  'No titles match your quick filter.': 'Шүүлтүүрт тохирох кино алга.',
  'Title, director, or cast…': 'Нэр, найруулагч эсвэл жүжигчин…',
  'Quick title filter': 'Нэрээр шүүх',
  'Filter loaded films by title': 'Кино нэрээр шүүх',
  // detail
  '← Back to films': '← Кинонууд руу буцах',
  'THE FRAME COLLECTION': 'FRAME ЦУГЛУУЛГА',
  'The story': 'Үйл явдал',
  'Directed by': 'Найруулагч',
  'Starring': 'Тоглосон',
  'Write a review ↗': 'Сэтгэгдэл бичих ↗',
  '✓ In your watchlist · Remove': '✓ Жагсаалтад байна · Хасах',
  '+ Add to watchlist': '+ Жагсаалтад нэмэх',
  'AFTER THE CREDITS': 'КИНО ДУУССАНЫ ДАРАА',
  'Community reviews': 'Хэрэглэгчдийн сэтгэгдэл',
  'No reviews yet. Share the first perspective on this film.': 'Сэтгэгдэл алга. Анхны сэтгэгдлийг бичээрэй.',
  'COMMUNITY SCORE': 'ХЭРЭГЛЭГЧДИЙН ҮНЭЛГЭЭ',
  'AI REVIEW MOOD': 'AI СЭТГЭГДЛИЙН ӨНГӨ АЯС',
  'Audiences mostly love this film.': 'Үзэгчдийн ихэнх нь энэ кинонд дуртай.',
  'Most viewers were disappointed.': 'Ихэнх үзэгч сэтгэл дундуур үлдсэн.',
  'Opinions are mixed.': 'Санал бодол холилдсон.',
  '😊 Positive': '😊 Эерэг',
  '😐 Neutral': '😐 Төвийг сахисан',
  '😞 Negative': '😞 Сөрөг',
  'Detected by AI sentiment analysis': 'AI сэтгэгдлийн шинжилгээгээр тодорхойлсон',
  // review form & picker
  'YOUR PERSPECTIVE MATTERS': 'ТАНЫ САНАЛ ЧУХАЛ',
  'Edit your review': 'Сэтгэгдлээ засах',
  'After the credits': 'Кино дууссаны дараа',
  'Share your take on': 'Сэтгэгдлээ хуваалцах:',
  'Your rating': 'Таны үнэлгээ',
  'Your review': 'Таны сэтгэгдэл',
  'Select a score from 1 to 10.': '1-ээс 10 хүртэл оноо сонгоно уу.',
  'Be thoughtful. Be honest. Keep it about the film. Maximum 5,000 characters.':
    'Бодолтой, үнэнч бичээрэй. Зөвхөн киноны тухай. Дээд тал нь 5000 тэмдэгт.',
  'Save changes': 'Хадгалах',
  'Publish review': 'Нийтлэх',
  'What stayed with you after the credits rolled?': 'Кино дууссаны дараа юу сэтгэлд тань үлдэв?',
  'Every film starts a conversation': 'Кино бүр яриа эхлүүлдэг',
  'Choose a film, give it a score from 1 to 10, and share your perspective. You can update your review any time.':
    'Кино сонгоод 1-10 оноо өгч, сэтгэгдлээ хуваалцаарай. Хэзээ ч засах боломжтой.',
  'A perspective worth sharing.': 'Хуваалцах үнэ цэнтэй бодол.',
  "Browse the films below. Sign in when you're ready to publish your review.":
    'Доорх кинонуудыг үзээрэй. Нийтлэхэд бэлэн болоод нэвтэрнэ үү.',
  'Find the film you watched': 'Үзсэн киногоо олох',
  'Search films ↗': 'Кино хайх ↗',
  'Review this film ↗': 'Сэтгэгдэл бичих ↗',
  'No matching films. Try a different title.': 'Тохирох кино алга. Өөр нэр оролдоно уу.',
  'Search by title…': 'Нэрээр хайх…',
  // pages guide
  'FIND YOUR WAY AROUND': 'ЗАМАА ОЛОХ',
  'Your guide to Frame': 'Frame-ийн хөтөч',
  'Discover a story, take a closer look, and make it part of your collection. Every screen is connected below.':
    'Түүх нээж, ойроос танилцаж, цуглуулгадаа нэм. Бүх дэлгэц доор холбогдсон.',
  'Home ↗': 'Нүүр ↗',
  'Browse films ↗': 'Кино үзэх ↗',
  'Movie detail ↗': 'Киноны дэлгэрэнгүй ↗',
  'My watchlist ↗': 'Миний жагсаалт ↗',
  'Sign in ↗': 'Нэвтрэх ↗',
  'The spotlight film, trending picks and recent community reviews.': 'Онцлох кино, эрэлттэй сонголт, сүүлийн сэтгэгдлүүд.',
  'Search the collection by title, director or cast, then filter by genre.': 'Нэр, найруулагч, жүжигчнээр хайж, төрлөөр шүүнэ.',
  'Read the story, discover the cast and explore community ratings.': 'Үйл явдал, жүжигчид болон үнэлгээтэй танилцана.',
  'Pick a film, sign in, then submit a score and a written review.': 'Кино сонгож, нэвтрээд оноо болон сэтгэгдэл илгээнэ.',
  'Your saved films, account summary and review history. Sign in to see your collection.':
    'Хадгалсан кино, бүртгэлийн мэдээлэл, сэтгэгдлийн түүх. Нэвтэрч үзнэ үү.',
  'Continue with your account and return to your next great watch.': 'Бүртгэлээрээ нэвтэрч үргэлжлүүлээрэй.',
  'Create an account to save films and share your perspective.': 'Кино хадгалах, сэтгэгдэл бичихийн тулд бүртгүүлээрэй.',
  // profile
  'YOUR LIFE IN FILM': 'ТАНЫ КИНОНЫ ЕРТӨНЦ',
  'Member since': 'Гишүүн болсон:',
  'Your watchlist': 'Таны жагсаалт',
  'Find more films ↗': 'Илүү кино олох ↗',
  'Your next movie night starts here. Browse films and add a few to your watchlist.':
    'Дараагийн кино үдэш эндээс эхэлнэ. Кино үзээд жагсаалтдаа нэмээрэй.',
  'Your reviews': 'Таны сэтгэгдлүүд',
  'Edit your review ↗': 'Сэтгэгдлээ засах ↗',
  'You haven’t reviewed a film yet. Your perspective belongs here.': 'Та одоогоор сэтгэгдэл бичээгүй байна.',
  'A collection': 'Таньд тохирсон',
  'that feels like you': 'цуглуулга',
  "Keep your next great watch close. Your account brings saved films and everything you've reviewed together in one place.":
    'Хадгалсан кино болон бичсэн сэтгэгдлүүд тань нэг дор.',
  'Sign in to your watchlist ↗': 'Жагсаалт руугаа нэвтрэх ↗',
  'Create an account': 'Бүртгэл үүсгэх',
  'YOUR PERSONAL COLLECTION': 'ТАНЫ ХУВИЙН ЦУГЛУУЛГА',
  'One place for': 'Гайхалтай түүх бүрийн',
  'every great story.': 'нэг газар.',
  'Save films you want to watch': 'Үзэх кинонуудаа хадгал',
  'Find your past reviews': 'Өмнөх сэтгэгдлээ ол',
  'Revisit and update your ratings': 'Үнэлгээгээ шинэчил',
  'Sign in to see your personal films and reviews.': 'Хувийн кино, сэтгэгдлээ харахын тулд нэвтэрнэ үү.',
  // login & register
  'WELCOME BACK': 'ТАВТАЙ МОРИЛ',
  'Back to the story': 'Түүх рүүгээ буцах',
  'Your watchlist and your next great film await.': 'Таны жагсаалт болон дараагийн кино хүлээж байна.',
  'New to Frame?': 'Frame-д шинэ үү?',
  'Join Frame': 'Бүртгүүлэх',
  'A PLACE FOR FILM PEOPLE': 'КИНО СОНИРХОГЧДЫН ГАЗАР',
  'Start your story': 'Түүхээ эхлүүл',
  'Save the films you love. Share what moves you.': 'Дуртай киногоо хадгалж, сэтгэгдлээ хуваалц.',
  'Create account ↗': 'Бүртгүүлэх ↗',
  'Already a member?': 'Бүртгэлтэй юу?',
  'Username:': 'Хэрэглэгчийн нэр:',
  'Username': 'Хэрэглэгчийн нэр',
  'Password:': 'Нууц үг:',
  'Password': 'Нууц үг',
  'Password confirmation:': 'Нууц үг давтах:',
  'Password confirmation': 'Нууц үг давтах',
  // delete & 404 pages
  'Delete this review': 'Сэтгэгдлээ устгах',
  'Delete your review?': 'Сэтгэгдлээ устгах уу?',
  'Your review of': 'Таны сэтгэгдэл',
  'will be removed permanently.': 'бүр мөсөн устгагдана.',
  'Yes, delete': 'Тийм, устгах',
  'Cancel': 'Болих',
  'ERROR 404': 'АЛДАА 404',
  'This scene was cut.': 'Энэ хэсэг хасагдсан байна.',
  'The page you are looking for does not exist.': 'Таны хайсан хуудас олдсонгүй.',
  'Back to home ↗': 'Нүүр хуудас руу ↗',
  // messages from the server
  'Your review has been deleted.': 'Таны сэтгэгдэл устгагдлаа.',
  'Your review has been saved.': 'Таны сэтгэгдэл хадгалагдлаа.',
  'Added to your watchlist.': 'Жагсаалтад нэмэгдлээ.',
  'Removed from your watchlist.': 'Жагсаалтаас хасагдлаа.',
  'Welcome to Frame. Your next great film is waiting.': 'Frame-д тавтай морил!',
};

// Text with numbers inside ("3 reviews", "169 minutes").
const MN_PATTERNS = [
  [/^(\d+) reviews?$/, '$1 сэтгэгдэл'],
  [/^(\d+) minutes$/, '$1 минут'],
  [/^(\d+) films? found$/, '$1 кино олдлоо'],
  [/^Your rating: (\d+) \/ 10$/, 'Таны үнэлгээ: $1 / 10'],
  [/^★ ([\d.]+) editorial$/, '★ $1 редакцийн'],
];

const ATTRS = ['placeholder', 'aria-label', 'title'];
const originals = new Map(); // node -> original English text
// A link like /?lang=mn also chooses the language.
const urlLang = new URLSearchParams(location.search).get('lang');
if (urlLang === 'mn' || urlLang === 'en') localStorage.setItem('lang', urlLang);
let currentLang = localStorage.getItem('lang') || 'en';

function translate(text) {
  const trimmed = text.trim().replace(/\s+/g, ' ');
  if (!trimmed) return null;
  let result = MN[trimmed];
  if (!result) {
    for (const [pattern, replacement] of MN_PATTERNS) {
      if (pattern.test(trimmed)) { result = trimmed.replace(pattern, replacement); break; }
    }
  }
  return result ? text.replace(text.trim(), result) : null;
}

function translateTree(root) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    if (node.parentElement?.closest('script, style, [data-no-translate]')) continue;
    const mn = translate(node.nodeValue);
    if (mn && mn !== node.nodeValue) {
      if (!originals.has(node)) originals.set(node, node.nodeValue);
      node.nodeValue = mn;
    }
  }
  root.querySelectorAll?.('[placeholder], [aria-label], [title]').forEach(el => {
    ATTRS.forEach(attr => {
      const value = el.getAttribute(attr);
      const mn = value && translate(value);
      if (mn) {
        el.dataset['en' + attr.replace('-', '')] ??= value;
        el.setAttribute(attr, mn);
      }
    });
  });
}

function restoreEnglish() {
  originals.forEach((text, node) => { node.nodeValue = text; });
  originals.clear();
  document.querySelectorAll('*').forEach(el => {
    ATTRS.forEach(attr => {
      const key = 'en' + attr.replace('-', '');
      if (el.dataset[key]) { el.setAttribute(attr, el.dataset[key]); delete el.dataset[key]; }
    });
  });
}

function applyLanguage() {
  document.documentElement.lang = currentLang;
  if (currentLang === 'mn') translateTree(document.body); else restoreEnglish();
  const button = document.querySelector('[data-lang-toggle]');
  if (button) button.textContent = currentLang === 'mn' ? '🌐 English' : '🌐 Монгол';
}

document.querySelector('[data-lang-toggle]')?.addEventListener('click', () => {
  currentLang = currentLang === 'mn' ? 'en' : 'mn';
  localStorage.setItem('lang', currentLang);
  applyLanguage();
});

// Text added later by other scripts (e.g. "Your rating: 7 / 10") is translated too.
new MutationObserver(mutations => {
  if (currentLang !== 'mn') return;
  mutations.forEach(m => m.addedNodes.forEach(n => {
    if (n.nodeType === Node.TEXT_NODE) {
      const mn = translate(n.nodeValue);
      if (mn) { originals.set(n, n.nodeValue); n.nodeValue = mn; }
    } else if (n.nodeType === Node.ELEMENT_NODE) {
      translateTree(n);
    }
  }));
}).observe(document.body, { childList: true, subtree: true });

applyLanguage();
