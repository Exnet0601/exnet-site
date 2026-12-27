/* 経理のAI簡易診断の結果（ai/shindan.html）。UTAGEの申し込みページから ?a=2141 の形（4つの答えの番号）で届く。
   計算も表示もブラウザの中だけで行う。選択肢の順番は、UTAGEのフォームの選択肢と同じにしておく */
(function () {
  var Q = {
    q1: ['ほとんど紙', 'メールやサイトからのデータが多い', '紙とデータが半々くらい'],
    q2: ['代表（ご自身）', '社員・スタッフ', '税理士事務所などに依頼'],
    q3: ['クラウド会計（freee・マネーフォワードなど）', 'パソコンに入れる会計ソフト（弥生会計など）', 'エクセルや手書き', 'わからない'],
    q4: ['3時間未満', '3〜10時間', '10〜20時間', '20時間以上', 'わからない']
  };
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
  var FIRST = [
    ['領収書の読み取りと一覧づくり', '領収書が紙で届くとのことですので、まず撮った写真を一覧にするところから始めると、入力の手間を減らせると思います。'],
    ['請求書と明細を集めて保存する作業', '書類がデータで届くとのことですので、集めて保存するところまでをAIに任せやすいと思います。'],
    ['紙とデータを1つの一覧にまとめる作業', '紙とデータの両方で届くとのことですので、まず1つの一覧にそろえると、あとの仕訳に進みやすくなると思います。']
  ];
  var FIRST_TAX = ['税理士事務所に渡す前の、書類の整理', '入力は外に依頼されているとのことですので、社内に残っている、書類を集めて整理するところから始めるのがよいと思います。'];

  function half(n) { return Math.max(Math.round(n * 2) / 2, 0.5); }
  function saving(a) {
    var s = SHARE[a[0]], h = HOURS[a[3]];
    var lo = half(h[0] * s[0] / 10), hi = half(h[1] * s[1] / 10);
    if (a[3] === 0) return ['月に', hi, '時間まで'];
    if (a[3] === 3) return ['月に', lo, '時間以上'];
    if (a[3] === 4) return ['月10時間なら', lo + '〜' + hi, '時間'];
    return ['月に', lo + '〜' + hi, '時間'];
  }
  function basis(a) {
    var s = SHARE[a[0]], r = s[0] + '\u2060〜\u2060' + s[1] + '割';   // \u2060：「4〜」と「6割」の間で改行させない
    return (a[3] === 4
      ? '経理の時間は「わからない」とのことですので、月10時間かかっている場合で計算しました。'
      : 'お答えいただいた「月に' + Q.q4[a[3]] + '」をもとに計算しました。') +
      '書類を集めて入力する作業が全体の' + r + 'を占めると仮定した、弊社の見積もりです。';
  }

  function $(k) { return document.querySelector('[data-sd="' + k + '"]'); }
  function set(k, v) { document.querySelectorAll('[data-sd="' + k + '"]').forEach(function (e) { e.textContent = v; }); }   // 画面と、PDF用の2枚の両方に入れる
  var form = document.querySelector('[data-sd-form]'), result = $('result'), keys = ['q1', 'q2', 'q3', 'q4'];

  function show(a) {
    keys.forEach(function (k, i) { set('a' + (i + 1), Q[k][a[i]]); form.elements[k].value = String(a[i] + 1); });
    set('a3s', Q.q3[a[2]].replace(/（.*）/, ''));   // PDFは幅が限られるので、かっこの中を省く
    var s = saving(a);
    set('pre', s[0]); set('num', s[1]); set('unit', s[2]); set('basis', basis(a));
    set('c-ai', COLLECT[a[0]][0]); set('c-hu', COLLECT[a[0]][1]);
    set('e-ai', ENTRY[a[1]][0]); set('e-hu', ENTRY[a[1]][1]);
    set('t-ai', TRIAL[a[2]]);
    var f = a[1] === 2 ? FIRST_TAX : FIRST[a[0]];
    set('first', f[0]); set('why', f[1]);
    result.hidden = false; $('answers').hidden = false; document.body.classList.add('sd-on');
  }
  function parse(v) {
    var m = /^([1-3])([1-3])([1-4])([1-5])$/.exec(v || '');
    return m ? m.slice(1).map(function (n) { return n - 1; }) : null;
  }

  var got = parse(new URLSearchParams(location.search).get('a'));
  if (got) show(got);
  else { $('edit').open = true; $('answers').hidden = true; }   // 答えの番号がないとき（URLが途中で切れたなど）は、ここで選んでもらう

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
