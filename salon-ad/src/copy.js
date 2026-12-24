// All on-screen words + voiceover. Edit here, then: npm run build
// [[...]] = highlighted word. Captions are the VO, split into beats.
export const COPY = {
  ro: {
    hooks: {
      A: { vo: 'Nu poți câștiga jocul ăsta. E inbox-ul tău.', beats: [[0, 1.75, ['NU POȚI CÂȘTIGA', '[[JOCUL ĂSTA.]]']], [1.75, 3, ['E INBOX-UL', '[[TĂU.]]']]] },
      B: { vo: 'Sună telefonul. Mâinile ocupate. Cine răspunde?', beats: [[0, 1.0, ['SUNĂ', '[[TELEFONUL.]]']], [1.0, 2.05, ['MÂINILE', '[[OCUPATE.]]']], [2.05, 3, ['CINE', '[[RĂSPUNDE?]]']]] },
      C: { vo: 'Boss final: „Aveți liber azi?”', beats: [[0, 3, ['BOSS [[FINAL]]']]] },
    },
    bossLine: ['Aveți liber', 'azi?'],
    act1: ['FIECARE MESAJ', '[[MAI PUNE UN BLOC.]]'], act2: ['ȘI NIMENI', '[[NU LE CURĂȚĂ.]]'],
    turn: ['PORNEȘTE', '[[PROGRAMAREA ONLINE.]]'], pick: ['CLIENȚII', '[[ÎȘI ALEG ORA.]]'], work: ['TU', '[[LUCREZI.]]'],
    cta: ['VREI ȘI PENTRU', '[[SALONUL TĂU?]]'], button: 'APASĂ MAI JOS',
    vo: ['Fiecare mesaj mai pune un bloc. Și nimeni nu le curăță.', 'Pornește programarea online.', 'Clienții își aleg ora. Tu lucrezi.', 'Vrei și pentru salonul tău? Apasă mai jos.'],
    hud: ['MESAJE', 'PROGRAMĂRI'], sim: 'Joc simulat. Interfață demonstrativă.', days: ['Lu', 'Ma', 'Mi', 'Jo', 'Vi'],
    ui: { title: 'Alege ora', service: 'Tuns și coafat', confirm: 'Confirmă', done: 'Programat', when: 'Joi, 14:30', caller: 'Client', incoming: 'Apel de intrare' },
    msg: { 2: ['Preț?', 'Alo?', 'Azi?'], 3: ['Aveți liber azi?', 'Cât costă?', 'Se poate mâine?', 'Mai lucrați?'], 4: ['Aveți loc la 14:00?', 'Pot muta programarea?'] },
  },
  ru: {
    hooks: {
      A: { vo: 'Эту игру не выиграть. Это ваш директ.', beats: [[0, 1.75, ['ЭТУ ИГРУ', '[[НЕ ВЫИГРАТЬ.]]']], [1.75, 3, ['ЭТО ВАШ', '[[ДИРЕКТ.]]']]] },
      B: { vo: 'Звонит телефон. Руки заняты. Кто ответит?', beats: [[0, 1.0, ['ЗВОНИТ', '[[ТЕЛЕФОН.]]']], [1.0, 2.05, ['РУКИ', '[[ЗАНЯТЫ.]]']], [2.05, 3, ['КТО', '[[ОТВЕТИТ?]]']]] },
      C: { vo: 'Финальный босс: «Есть место сегодня?»', beats: [[0, 3, ['ФИНАЛЬНЫЙ [[БОСС]]']]] },
    },
    bossLine: ['Есть место', 'сегодня?'],
    act1: ['КАЖДОЕ СООБЩЕНИЕ', '[[ЕЩЁ ОДИН БЛОК.]]'], act2: ['И НИКТО', '[[ИХ НЕ УБИРАЕТ.]]'],
    turn: ['ВКЛЮЧИТЕ', '[[ОНЛАЙН-ЗАПИСЬ.]]'], pick: ['КЛИЕНТЫ САМИ', '[[ВЫБИРАЮТ ВРЕМЯ.]]'], work: ['ВЫ', '[[РАБОТАЕТЕ.]]'],
    cta: ['ХОТИТЕ ТАК ЖЕ', '[[ДЛЯ САЛОНА?]]'], button: 'ЖМИТЕ НИЖЕ',
    vo: ['Каждое сообщение — ещё один блок. И никто их не убирает.', 'Включите онлайн-запись.', 'Клиенты сами выбирают время. Вы работаете.', 'Хотите так же для салона? Жмите ниже.'],
    hud: ['СООБЩЕНИЯ', 'ЗАПИСИ'], sim: 'Имитация игры. Демо-интерфейс.', days: ['Пн', 'Вт', 'Ср', 'Чт', 'Пт'],
    ui: { title: 'Выберите время', service: 'Стрижка и укладка', confirm: 'Записаться', done: 'Вы записаны', when: 'Чт, 14:30', caller: 'Клиент', incoming: 'Входящий вызов' },
    msg: { 2: ['Цена?', 'Алло?', 'Когда?'], 3: ['Есть место?', 'Сколько стоит?', 'А завтра?', 'Вы открыты?'], 4: ['Есть окно на 14:00?', 'Можно перенести?'] },
  },
  en: {
    hooks: {
      A: { vo: "You can't win this game. It's your inbox.", beats: [[0, 1.75, ["YOU CAN'T WIN", '[[THIS GAME.]]']], [1.75, 3, ["IT'S YOUR", '[[INBOX.]]']]] },
      B: { vo: 'Phone ringing. Hands full. Who picks up?', beats: [[0, 1.0, ['PHONE', '[[RINGING.]]']], [1.0, 2.05, ['HANDS', '[[FULL.]]']], [2.05, 3, ['WHO', '[[PICKS UP?]]']]] },
      C: { vo: 'Final boss: "Any free slots today?"', beats: [[0, 3, ['FINAL [[BOSS]]']]] },
    },
    bossLine: ['Any free slots', 'today?'],
    act1: ['EVERY MESSAGE', '[[DROPS A BLOCK.]]'], act2: ['AND NOBODY', '[[CLEARS THEM.]]'],
    turn: ['TURN ON', '[[ONLINE BOOKING.]]'], pick: ['CLIENTS', '[[PICK A TIME.]]'], work: ['YOU KEEP', '[[WORKING.]]'],
    cta: ['WANT THIS FOR', '[[YOUR SALON?]]'], button: 'TAP BELOW',
    vo: ['Every message drops a block. And nobody clears them.', 'Turn on online booking.', 'Clients pick a time. You keep working.', 'Want this for your salon? Tap below.'],
    hud: ['MESSAGES', 'BOOKINGS'], sim: 'Simulated game. Demo interface.', days: ['Mo', 'Tu', 'We', 'Th', 'Fr'],
    ui: { title: 'Pick a time', service: 'Cut and styling', confirm: 'Confirm', done: 'Booked', when: 'Thu, 14:30', caller: 'Client', incoming: 'Incoming call' },
    msg: { 2: ['Price?', 'Hello?', 'Today?'], 3: ['Any free slots?', 'How much is it?', 'Is Friday ok?', 'Are you open?'], 4: ['Got a slot at 14:00?', 'Can I reschedule?'] },
  },
};
// VO windows (seconds): each line must start and finish inside its window.
export const VO_WIN = { hook: [0.1, 3.0], b1: [3.1, 6.45], b2: [7.65, 9.95], b3: [10.1, 12.95], b4: [13.1, 15.9] };
