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
    ['これまでの仕訳の決まりに沿って、勘定科目の案を出す', '決まりを最初に書き出し、迷った科目を決める'],
    ['これまでの仕訳の決まりに沿って、勘定科目の案を出す', '担当の方が案を確かめ、迷った科目を決める'],
    ['税理士事務所に渡す前に、日付・金額・用途を整理し、勘定科目の案を付ける', '社内で行う範囲を、税理士事務所と先に決める']
  ];
  var TRIAL = [
    '会計ソフトから書き出したデータをもとに、月次の試算表を下書きする',
    '会計ソフトから書き出したデータをもとに、月次の試算表を下書きする',
    '整理した一覧から、月ごとの収支の表を下書きする',
    '会計ソフトのデータを書き出せる場合に、月次の試算表を下書きする'
  ];
  // 手紙（1枚目）の、答えで変わる文。もとの文は代表が書いたもの（紙とデータが半々・代表が入力・月3〜10時間の場合）
  var ARRIVE = ['領収書や請求書はほとんどが紙で届き、', '領収書や請求書はメールやサイトからのデータが中心で、', '領収書や請求書は紙とデータが半々、'];
  var WHO = ['代表の方がご自身で', '社員・スタッフの方が'];
  var SOFT = ['クラウド会計に入力し、', '会計ソフトに入力し、', 'エクセルや紙に記録し、', '仕訳を入力し、'];
  var SOFT_TAX = ['会計ソフトはクラウド会計をお使いで、', '会計ソフトはパソコンに入れるものをお使いで、', '社内ではエクセルや紙に記録し、', ''];
  var SPENT = ['経理にかかる時間は月3時間未満とのこと。', '経理に月3〜10時間かかっているとのこと。', '経理に月10〜20時間かかっているとのこと。', '経理に月20時間以上かかっているとのこと。', '経理にかかる時間は分からないとのこと。'];
  var FIRST = ['領収書の読み取りと一覧づくり', '請求書や明細を集めて保存する作業', '紙とデータを1つの一覧にまとめる作業'];
  var PHOTO = '紙の資料をスマホで撮影いただければ、日付や支払先、金額の読み取りはAIに任せられます。';
  var FETCH = '最初にログインの許可を出していただければ、メールや各サイトから集めて、決まったフォルダに保存するところまでをAIに任せられます。';

  function half(n) { return Math.max(Math.round(n * 2) / 2, 0.5); }
  function now(a) {
    return 'いただいた回答によると、' + ARRIVE[a[0]] +
      (a[1] === 2 ? '仕訳の入力は税理士事務所などに依頼し、' + SOFT_TAX[a[2]] : WHO[a[1]] + SOFT[a[2]]) + SPENT[a[3]];
  }
  function first(a) {
    return 'この場合は、' + (a[1] === 2 ? '税理士事務所に渡す前の書類の整理' : FIRST[a[0]]) + 'から、AIに任せるのがよいかと存じます。';
  }
  function how(a) {
    return (a[0] === 1 ? FETCH : PHOTO) +
      (a[1] === 2 ? '整理した一覧があると、税理士事務所にも渡しやすくなります。'
        : a[0] === 1 ? '書類がそろうことで、次の仕訳も進みやすくなります。' : 'この一覧がそろうことで、次の仕訳も進みやすくなります。');
  }
  function time(a) {
    var s = SHARE[a[0]], h = HOURS[a[3]];
    var lo = half(h[0] * s[0] / 10), hi = half(h[1] * s[1] / 10);
    if (a[3] === 0) return '短縮できる時間は、月に最大' + hi + '時間が目安です。';
    if (a[3] === 3) return '短縮できる時間は、月に' + lo + '時間以上が目安です。';
    return (a[3] === 4 ? '経理に月10時間かかっている場合、' : '') + '短縮できる時間は、月に' + lo + '〜' + hi + '時間が目安です。';
  }
  function basis(a) {
    var s = SHARE[a[0]];   // \u2060：「4〜」と「6割」の間で改行させない
    return '書類を集めて入力する作業が全体の' + s[0] + '\u2060〜\u2060' + s[1] + '割と仮定した計算ですので、実際の時間とは差が出ることもございます。';
  }

  function $(k) { return document.querySelector('[data-sd="' + k + '"]'); }
  function set(k, v) { document.querySelectorAll('[data-sd="' + k + '"]').forEach(function (e) { e.textContent = v; }); }   // 画面と、PDF用の2枚の両方に入れる
  var form = document.querySelector('[data-sd-form]'), result = $('result'), keys = ['q1', 'q2', 'q3', 'q4'];

  function show(a) {
    keys.forEach(function (k, i) { form.elements[k].value = String(a[i] + 1); });
    set('l-now', now(a)); set('l-first', first(a)); set('l-how', how(a)); set('l-time', time(a)); set('l-basis', basis(a));
    set('c-ai', COLLECT[a[0]][0]); set('c-hu', COLLECT[a[0]][1]);
    set('e-ai', ENTRY[a[1]][0]); set('e-hu', ENTRY[a[1]][1]);
    set('t-ai', TRIAL[a[2]]);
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
  $('copy').addEventListener('click', function () {
    var b = this, t = $('prompt').textContent;
    var done = function () { b.textContent = 'コピーしました'; setTimeout(function () { b.textContent = '文をコピーする'; }, 2000); };
    if (navigator.clipboard) navigator.clipboard.writeText(t).then(done, function () {});
  });
  $('book').addEventListener('click', function () { if (window.gtag) gtag('event', 'ai_tanaoroshi_click'); });
})();
