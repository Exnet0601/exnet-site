/* 経理のAI簡易診断の結果（ai/shindan.html）。UTAGEの申し込みページから ?a=2141 の形（4つの答えの番号）で届く。
   計算も表示もブラウザの中だけで行う。並び順はUTAGEのフォームと build.py の SD_QS の選択肢に対応している（変えるときは3か所とも直す） */
(function () {
  // 資料集めと入力に当たる分（弊社の仮の見積もり）。紙が多いほど、撮る・スキャンする作業が人に残るので低くする
  var SHARE = [[3, 5], [5, 7], [4, 6]];
  var HOURS = [[0, 3], [3, 10], [10, 20], [20, 0], [10, 10]];

  var COLLECT = [
    ['撮った写真から日付・支払先・金額を読み取り、一覧にして保存する', '紙の領収書をスマホで撮る、またはスキャンする'],
    ['メールや各サイトから請求書・明細を集め、決まったフォルダに保存する', 'ログインの許可を出し、届いていない書類がないか確かめる'],
    ['データの分を集め、紙の分は撮った写真から読み取って、同じ一覧にまとめる', '紙の分をスマホで撮る、またはスキャンする']
  ];
  var ENTRY = [
    ['これまでの仕訳の決まりに沿って、勘定科目の案を出す', '最初に仕訳の決まりを書き出し、AIが迷った科目を決める'],
    ['これまでの仕訳の決まりに沿って、勘定科目の案を出す', '担当の方が案を確かめ、AIが迷った科目を決める']
  ];
  var TRIAL = [
    '会計ソフトから書き出したデータをもとに、月次の試算表を下書きする',
    '会計ソフトから書き出したデータをもとに、月次の試算表を下書きする',
    '整理した一覧から、月ごとの収支の表を下書きする',
    '会計ソフトのデータを書き出せる場合に、月次の試算表を下書きする'
  ];
  // 仕訳を税理士事務所などに任せている方（2問目の3つ目）だけの文。並びは1問目（紙／データ／半々）
  // この方々は経理に時間をかけていないので、時間より先に「仕訳を社内に移せる場合の費用」を伝える（12-28 代表の指摘）。費用が下がるとは言い切らない。相手の費用は推測しない
  // 紙はまとめて渡すのがいちばん手間が少ないので、撮影はすすめない。費用の見直しを優先する場合は、受け取りを紙からデータに切り替える
  var KEEP = '紙の書類を、今までどおり税理士事務所に渡す';
  // どんな場合に、何を税理士と確かめるのかまで書く。「ご相談ください」だけだと前後とつながらない（12-28 代表の指摘）
  var CONTRACT = '決算時以外にも税務の相談をされる場合は、契約に残す範囲を、税理士の先生とご確認ください。';
  var TAX = {
    collect: [
      ['データで届く分があれば、集めて共有フォルダに保存する', KEEP],
      ['メールや各サイトから集め、共有フォルダに保存する', COLLECT[1][1]],
      ['データで届く分を集め、共有フォルダに保存する', KEEP]
    ],
    trial: '届いた試算表を読み、前月から変わったところを整理する',
    entry: ['仕訳を社内に移す場合に、勘定科目の案を出す', '案を確かめ、AIが迷った科目を決める'],
    fee: [
      '貴社でも、仕訳を社内に移せる場合は、税理士費用を見直せる可能性がございます。ただし、紙の書類をデータに替える手間は増えます。また、' + CONTRACT,
      '貴社でも、仕訳を社内に移せる場合は、税理士費用を見直せる可能性がございます。書類の多くがデータで届いているため、移す準備も進めやすいかと存じます。ただし、' + CONTRACT,
      '貴社でも、仕訳を社内に移せる場合は、税理士費用を見直せる可能性がございます。データで届く分から、少しずつ移す進め方もございます。ただし、' + CONTRACT
    ],
    first: [
      '費用の見直しを優先される場合は、請求書や明細の受け取りを、紙からデータに切り替えるところから始めるのがよいかと存じます。',
      'まずは、書類を集める作業からAIに任せるのがよいかと存じます。',
      'まずは、データで届く書類を集める作業からAIに任せるのがよいかと存じます。'
    ],
    how: [
      '手間を増やしたくない場合は、紙の書類を今までどおりお渡しいただき、届いた試算表から前月との違いを整理する作業をAIに任せる方法がございます。',
      '最初に各サイトへのログインを許可していただければ、AIが書類を集め、税理士事務所との共有フォルダに保存します。',
      '各サイトへのログインを許可していただければ、AIが書類を集め、税理士事務所との共有フォルダに保存します。紙の書類は、撮影すると手間が増えますので、今までどおりお渡しください。'
    ],
    share: [null, [5, 7], [2, 3]],   // 弊社の仮の見積もり。紙の分は減らないので、半々は低くする
    work: [null, '書類を集めて渡すまでの作業', 'データで届く書類を集める作業']
  };
  // 手紙（1枚目）の、答えで変わる文。もとの文は代表が書いたもの（紙とデータが半々・代表が入力・月3〜10時間の場合）
  var ARRIVE = ['領収書や請求書はほとんどが紙で届き、', '領収書や請求書はメールやサイトからのデータが中心で、', '領収書や請求書は紙とデータが半々で、'];
  var WHO = ['代表者様ご自身', '社員・スタッフの方'];
  var SOFT = ['クラウド会計への入力は', '会計ソフトへの入力は', 'エクセルや紙への記録は', '仕訳の入力は'];
  var SOFT_TAX = ['会計ソフトはクラウド会計をお使いで、', '会計ソフトはパソコンにインストールするものをお使いで、', '社内ではエクセルや紙に記録されており、', ''];
  var SPENT = ['経理にかかる時間は月3時間未満と伺いました。', '経理にかかる時間は月3\u2060〜\u206010時間と伺いました。', '経理にかかる時間は月10\u2060〜\u206020時間と伺いました。', '経理にかかる時間は月20時間以上と伺いました。', '経理にかかる時間は分からないとのお答えでした。'];
  var FIRST = ['領収書の読み取りと一覧づくり', '請求書や明細を集めて保存する作業', '紙とデータを1つの一覧にまとめる作業'];
  var HOW = [
    '紙の書類をスマホで撮影していただければ、AIが日付や支払先、金額を読み取り、一覧にします。一覧ができると、次の仕訳も進めやすくなります。',
    '最初に各サイトへのログインを許可していただければ、AIがメールや各サイトから書類を集め、決まったフォルダに保存します。書類がそろうと、次の仕訳も進めやすくなります。',
    '紙の書類をスマホで撮影していただければ、AIが日付や支払先、金額を読み取り、データで届いた分と合わせて一覧にします。一覧ができると、次の仕訳も進めやすくなります。'
  ];

  function half(n) { return Math.max(Math.round(n * 2) / 2, 0.5); }
  function now(a) {
    return 'ご回答によると、' + ARRIVE[a[0]] +
      (a[1] === 2 ? '仕訳の入力は税理士事務所などに依頼されているとのことでした。' + SOFT_TAX[a[2]] : SOFT[a[2]] + WHO[a[1]] + 'がされているとのことでした。') + SPENT[a[3]];
  }
  function first(a) {
    return a[1] === 2 ? TAX.first[a[0]] : 'この場合は、' + FIRST[a[0]] + 'からAIに任せるのがよいかと存じます。';
  }
  function how(a) { return (a[1] === 2 ? TAX.how : HOW)[a[0]]; }
  function share(a) { return (a[1] === 2 ? TAX.share : SHARE)[a[0]]; }
  function time(a) {
    // 直前（TAX.how）ですすめた方法を打ち消さないよう、時間は減らないことと、よくなる点を一緒に伝える（12-28 代表の指摘）
    if (!share(a)) return 'この方法で短縮できる時間はわずかですが、試算表を確認しやすくなります。';
    var s = share(a), h = HOURS[a[3]];
    var lo = half(h[0] * s[0] / 10), hi = half(h[1] * s[1] / 10);
    if (a[3] === 0) return '短縮できる時間は、月に最大' + hi + '時間が目安です。';
    if (a[3] === 3) return '短縮できる時間は、月に' + lo + '時間以上が目安です。';
    return (a[3] === 4 ? '仮に月10時間かかっている場合、' : '') + '短縮できる時間は、月に' + lo + '\u2060〜\u2060' + hi + '時間が目安です。';
  }
  function basis(a) {
    if (!share(a)) return a[3] === 2 || a[3] === 3
      ? 'なお、経理にかかる時間は、請求書の発行や入金の確認など、ほかの作業が多くを占めている可能性がございます。無料相談で内訳をお伺いいたします。'
      : '';
    var s = share(a);   // \u2060：「4〜」と「6割」の間で改行させない
    return '経理にかかる時間の' + s[0] + '\u2060〜\u2060' + s[1] + '割を、' + (a[1] === 2 ? TAX.work[a[0]] : '書類を集めて入力する作業') + 'が占めると仮定した計算ですので、実際の時間とは差が出ることもございます。';
  }

  function $(k) { return document.querySelector('[data-sd="' + k + '"]'); }
  function set(k, v) { document.querySelectorAll('[data-sd="' + k + '"]').forEach(function (e) { e.textContent = v; }); }   // 画面と、PDF用の2枚の両方に入れる
  var form = document.querySelector('[data-sd-form]'), result = $('result'), keys = ['q1', 'q2', 'q3', 'q4'];

  function show(a) {
    keys.forEach(function (k, i) { form.elements[k].value = String(a[i] + 1); });
    set('l-now', now(a)); if (a[1] === 2) set('l-fee', TAX.fee[a[0]]); set('l-first', first(a)); set('l-how', how(a)); set('l-time', time(a)); set('l-basis', basis(a));
    var tax = a[1] === 2, c = (tax ? TAX.collect : COLLECT)[a[0]];
    set('l-try', tax ? '届いた試算表をAIで読む手順' : '領収書10枚で試す手順');
    set('try-h', tax ? '届いた試算表を、AIで読む手順' : '領収書10枚を、AIで一覧にする手順');
    document.querySelectorAll('[data-sd-for]').forEach(function (e) { e.hidden = (e.getAttribute('data-sd-for') === 'tax') !== tax; });
    set('c-ai', c[0]); set('c-hu', c[1]);
    var e = tax ? TAX.entry : ENTRY[a[1]]; set('e-ai', e[0]); set('e-hu', e[1]);
    set('t-ai', tax ? TAX.trial : TRIAL[a[2]]);
    result.hidden = false; document.body.classList.add('sd-on');
  }
  function parse(v) {
    var m = /^([1-3])([1-3])([1-4])([1-5])$/.exec(v || '');
    return m ? m.slice(1).map(function (n) { return n - 1; }) : null;
  }

  var got = parse(new URLSearchParams(location.search).get('a'));
  if (got) show(got);
  else $('edit').open = true;   // 答えの番号がないとき（URLが途中で切れたなど）は、ここで選んでもらう

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var v = keys.map(function (k) { return form.elements[k].value; }).join(''), a = parse(v);
    if (!a) return;
    show(a); $('edit').open = false;
    history.replaceState(null, '', location.pathname + '?a=' + v);
    result.scrollIntoView({ block: 'start' });
  });
  $('print').addEventListener('click', function () { if (window.gtag) gtag('event', 'ai_shindan_print'); window.print(); });
  document.querySelectorAll('[data-sd-copy]').forEach(function (e) { e.addEventListener('click', function () {
    var b = this, t = b.previousElementSibling.textContent;
    var done = function () { b.textContent = 'コピーしました'; setTimeout(function () { b.textContent = '文をコピーする'; }, 2000); };
    if (navigator.clipboard) navigator.clipboard.writeText(t).then(done, function () {});
  }); });
  $('book').addEventListener('click', function () { if (window.gtag) gtag('event', 'keiri_soudan_click'); });
})();
