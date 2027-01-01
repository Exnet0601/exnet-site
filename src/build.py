"""エクスネット コーポレートサイト（デザイン v0.1）を書き出す。
使い方：python3 build.py  →  ../site/ に HTML と site.css を出す。
原稿はこのファイルの中に直接書いている。色・余白はデザインシステム「エクスネット」のトークンだけを使う。
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'site')
os.makedirs(OUT, exist_ok=True)

# ---------- CSS：トークン → 部品（bundle.css）→ ページ組み（site.css） ----------
tokens = subprocess.run([sys.executable, os.path.join(HERE, 'tokens_css.py'), os.path.join(HERE, 'tokens.json')],
                        capture_output=True, text=True, check=True).stdout
bundle = open(os.path.join(HERE, 'bundle.css')).read()
site = open(os.path.join(HERE, 'site.css')).read()
import shutil
for _f in ('ikai.webp', 'fv-pc.webp', 'fv-sp.webp', 'ogp.png', 'favicon.svg', 'apple-touch-icon.png', 'logo-square.png', 'security-action-2star.png'): shutil.copy(os.path.join(HERE, _f), os.path.join(OUT, _f))
shutil.copytree(os.path.join(HERE, 'docs'), os.path.join(OUT, 'docs'), dirs_exist_ok=True)   # サービス資料のPDF
shutil.copytree(os.path.join(HERE, 'ai'), os.path.join(OUT, 'ai'), dirs_exist_ok=True)   # /ai/ の動画と静止画（名刺のQRから来る人向け）
if os.path.isdir(os.path.join(HERE, 'col-img')): shutil.copytree(os.path.join(HERE, 'col-img'), os.path.join(OUT, 'col-img'), dirs_exist_ok=True)   # コラムの写真（一次情報だけ）
_css = '/* tokens（tokens.json から生成） */\n' + tokens + '\n' + bundle + '\n' + site
open(os.path.join(OUT, 'site.css'), 'w').write(_css)
# CSSが変わるたびにURLを変え、ブラウザに古いCSSが残って新しいHTMLと食い違うのを防ぐ
import hashlib
CSS_VER = hashlib.sha1(_css.encode()).hexdigest()[:8]
# 画像も中身が変わったらURLが変わるように版を付ける（スマホに古い画像が残るのを防ぐ）
def _ver(f):
    with open(os.path.join(HERE, f), 'rb') as fh: return hashlib.sha1(fh.read()).hexdigest()[:8]
FV_PC_VER, FV_SP_VER = _ver('fv-pc.webp'), _ver('fv-sp.webp')

# ---------- 共通部品 ----------
ARROW = '<svg width="14" height="10" viewBox="0 0 14 10" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><path d="M0 5h12M8 1l4 4-4 4"/></svg>'
def logo(cid):
    # EXNET ロゴタイプ（案G、104×22、線の太さ2.8px。X の右上がりの線が交点で途切れ、2本の線が重なって走る形）
    import math
    w = 2.8; h = w / 2; t, b = 3 + h, 19 - h
    E = lambda x, ww=13: f'M{x+ww} {t}H{x+h}V{b}H{x+ww}M{x+h} 11H{x+ww-1.5}'
    X0, X1 = 21, 37; mx, my = (X0 + X1) / 2, 11; gap = 2.4
    L = math.hypot(X1 - X0, 18); ux, uy = (X1 - X0) / L, 18 / L
    ax, ay, cx, cy = mx + ux * gap, my - uy * gap, mx - ux * gap, my + uy * gap
    return (f'<svg class="logo" viewBox="0 0 104 22" width="104" height="22" role="img" aria-label="EXNET">'
            f'<defs><clipPath id="{cid}"><rect x="0" y="3" width="104" height="16"/></clipPath></defs>'
            f'<g fill="none" stroke="currentColor" stroke-width="{w}" clip-path="url(#{cid})">'
            f'<path d="{E(0)}"/><path d="M{X0} 2L{X1} 20"/><path d="M{X1} 2L{ax:.2f} {ay:.2f}M{cx:.2f} {cy:.2f}L{X0} 20"/>'
            f'<path d="M{45+h} 20V{t}L{60-h} {b}V2"/><path d="{E(68)}"/><path d="M89 {t}H104M96.5 {t}V20"/></g></svg>')

TOC_JS = "<script>\n(function(){var t=document.querySelector('.side-toc');if(!t)return;\nfunction chk(){var r=t.getBoundingClientRect(),hit=false;document.querySelectorAll('.ex-hero, .ex-fcta').forEach(function(n){var b=n.getBoundingClientRect();if(b.bottom>r.top&&b.top<r.bottom)hit=true;});t.classList.toggle('is-hidden',hit);}\nchk();addEventListener('scroll',chk,{passive:true});addEventListener('resize',chk);})();\n</script>"
def circle(): return f'<span class="ex-circle">{ARROW}</span>'
def more(label, href): return f'<a class="ex-more" href="{href}">{label}{circle()}</a>'
def rel_cols(fnames, h2=True):
    """関連コラムへのリンク。サービス・料金・事例からコラムへ内部リンクを張る"""
    items = ''.join(f'<li><a href="{f}">{json.load(open(os.path.join(HERE, "columns", f.replace(".html", ".json"))))["title"].split("｜")[0]}</a></li>' for f in fnames)
    return (f'<h2>関連するコラム</h2>' if h2 else '') + f'<ul class="rel-cols">{items}</ul>'
def btn(label, href, kind='primary', extra=''): return f'<a class="ex-btn ex-btn--{kind} {extra}" href="{href}">{label}<span class="ex-arrow">→</span></a>'

# 2本柱をそのまま並べる（12-29 代表）。料金と契約はマーケティング支援だけのものなので、ナビには出さず、マーケティング支援のページ・トップの会社情報・フッターから入る
NAV = [('ai', 'AI経営改善', 'ai-keiei.html'), ('service', 'マーケティング支援', 'service.html'), ('case', '事例', 'case.html'),
       ('approach', '考え方', 'approach.html'), ('company', '会社情報', 'company.html')]
UTIL = [('コラム', 'column.html'), ('お知らせ', 'company.html#news'), ('代表メッセージ', 'message.html')]

def header(cur):
    cta = '<a class="ex-btn ex-btn--secondary ex-btn--header" href="download.html">資料請求</a><a class="ex-btn ex-btn--primary ex-btn--header" href="contact.html">無料相談</a>'
    mcta = '<a href="download.html">資料請求</a><a href="contact.html">無料相談（オンライン45分）</a>'
    if cur in ('top', 'company'):   # 会社全体のページは、2つの相談の窓口が並ぶ下の帯へ送る
        cta = cta.replace('contact.html', '#inquiry')
        mcta = '<a href="download.html">資料請求</a><a href="#inquiry">無料相談（オンライン45分）</a>'
    if cur == 'ai':   # 資料請求と無料相談（45分）はマーケティング支援のものなので、AI導入支援のページではAI経営改善の無料相談（45分）の申し込みだけにする
        cta = f'<a class="ex-btn ex-btn--primary ex-btn--header" href="{AI_BOOK}" data-ai-book>AI経営改善の相談</a>'
        mcta = f'<a href="{AI_BOOK}" data-ai-book>AI経営改善の無料相談（オンライン45分）</a>'
    nav = ''.join(f'<a class="ex-ul{" is-current" if k == cur else ""}" href="{h}">{l}</a>' for k, l, h in NAV)
    util = ''.join(f'<a class="ex-ul" href="{h}">{l}</a>' for l, h in UTIL)
    menu = ''.join(f'<li><a href="{h}">{l}<span>›</span></a></li>' for _, l, h in NAV + [(0, 'コラム', 'column.html'), (0, '代表メッセージ', 'message.html'), (0, 'PMVV', 'mission.html')])
    return f'''<div class="site-head">
<header class="ex-header"><div class="wrap--header">
<div class="ex-header__util">{util}</div>
<div class="ex-header__main"><span class="ex-header__logo"><a href="index.html" aria-label="エクスネット トップへ">{logo("lg-h")}</a></span>
<nav class="ex-header__nav" aria-label="メインメニュー">{nav}</nav>
<div class="ex-header__cta">{cta}</div></div>
</div></header>
<header class="ex-mhead"><span class="ex-mhead__logo"><a href="index.html" aria-label="エクスネット トップへ">{logo("lg-m")}</a></span><button class="ex-mhead__btn" id="menu-open" aria-label="メニューを開く" aria-controls="mmenu" aria-expanded="false"><i></i><i></i><i></i></button></header>
</div>
<div class="mmenu" id="mmenu" hidden><div class="ex-mmenu">
<div class="ex-mmenu__top"><span class="ex-mmenu__logo">{logo("lg-mm")}</span><button class="ex-mmenu__close" id="menu-close" aria-label="メニューを閉じる">×</button></div>
<ul>{menu}</ul>
<div class="ex-mmenu__cta">{mcta}</div>
</div></div>'''

FCTA_ITEMS = {
 'download': f'''<div><h3>資料請求</h3><p>進め方、2つの入り方、料金と契約の条件をまとめた資料をお送りします。</p><a class="ex-sqbtn" href="download.html">資料を受け取る{circle()}</a></div>''',
 'contact': f'''<div><h3>無料相談</h3><p>オンライン45分。いまのご商談のどこから手を付けるとよいかをお伝えします。</p><a class="ex-sqbtn" href="contact.html">相談を申し込む{circle()}</a></div>''',
 'note': f'''<div><h3>代表の実録</h3><p>代表の猪飼が、日々の支援で考えていることを note に書いています。</p><a class="ex-sqbtn" href="https://note.com/exnet" target="_blank" rel="noopener">note を読む{circle()}</a></div>''',
}
def foot_cta(skip=None):
    items = [v for k, v in FCTA_ITEMS.items() if k != skip]
    cls = 'ex-fcta' if len(items) == 3 else 'ex-fcta ex-fcta--2'
    return f'<section class="{cls}" aria-label="お問い合わせ">\n' + '\n'.join(items) + '\n</section>'
# トップだけの申し込み帯：AI導入とマーケティングで窓口を分ける（contact.html は商談・リスト・広告の相談用のため）
TOP_CTA = f'''<section class="ex-fcta" id="inquiry" aria-label="お問い合わせ">
<div><h3>AI経営改善のご相談</h3><p>オンライン45分。AIに任せる最初の仕事を、一緒に決めます。</p><a class="ex-sqbtn" href="https://ut.exnet.biz/p/tanaoroshi?utm_source=exnet_top&amp;utm_medium=referral">日時を選ぶ{circle()}</a></div>
<div><h3>マーケティングのご相談</h3><p>オンライン45分。いまのご商談の、どこから手を付けるかをお伝えします。</p><a class="ex-sqbtn" href="contact.html">日時を選ぶ{circle()}</a></div>
<div><h3>資料請求</h3><p>マーケティング支援の進め方、料金と契約の条件をまとめた資料です。</p><a class="ex-sqbtn" href="download.html">資料を受け取る{circle()}</a></div>
</section>'''

FOOTER = f'''<footer class="foot"><div class="wrap wrap--foot">
<div class="foot__in">
<div><div class="foot__logo">{logo("lg-f")}</div><p class="foot__addr">株式会社エクスネット<br>〒102-0083 東京都千代田区麹町1-4-4 ZENITAKA ANNEX<br>03-6262-1694</p></div>
<div class="foot__map">
<div><h4>サービス</h4><ul><li><a class="ex-ul" href="ai-keiei.html">AI経営改善</a></li><li><a class="ex-ul" href="service.html">マーケティング支援</a></li><li><a class="ex-ul" href="course.html">講座・スクールの方へ</a></li><li><a class="ex-ul" href="case.html">事例</a></li><li><a class="ex-ul" href="price.html">マーケティング支援の料金と契約</a></li><li><a class="ex-ul" href="approach.html">考え方</a></li><li><a class="ex-ul" href="column.html">コラム</a></li><li><a class="ex-ul" href="sheet.html">試算ツール</a></li></ul></div>
<div><h4>会社情報</h4><ul><li><a class="ex-ul" href="company.html">会社概要</a></li><li><a class="ex-ul" href="message.html">代表メッセージ</a></li><li><a class="ex-ul" href="mission.html">PMVV</a></li><li><a class="ex-ul" href="dx.html">DX戦略</a></li><li><a class="ex-ul" href="company.html#news">お知らせ</a></li></ul></div>
<div><h4>お問い合わせ</h4><ul><li><a class="ex-ul" href="download.html">資料請求</a></li><li><a class="ex-ul" href="ai-keiei.html#contact">AI経営改善の無料相談</a></li><li><a class="ex-ul" href="contact.html">マーケティングの無料相談</a></li></ul></div>
</div></div>
<div class="foot__legal"><span class="foot__links"><a class="ex-ul" href="privacy.html">プライバシーポリシー</a><a class="ex-ul" href="security.html">情報セキュリティ基本方針</a></span><span>© Exnet Co., Ltd.</span></div>
</div></footer>'''

MENU_JS = '''<script>
(function(){var m=document.getElementById('mmenu'),o=document.getElementById('menu-open'),c=document.getElementById('menu-close');
if(!m||!o)return;function s(v){m.hidden=!v;o.setAttribute('aria-expanded',v?'true':'false');document.body.style.overflow=v?'hidden':'';if(v)c.focus();else o.focus();}
o.addEventListener('click',function(){s(true)});c.addEventListener('click',function(){s(false)});
m.addEventListener('click',function(e){var a=e.target.closest('a');if(a&&a.getAttribute('href').charAt(0)==='#')s(false)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!m.hidden)s(false)});})();
</script>'''

TOP_JS = """<script>
(function(){try{history.scrollRestoration='manual'}catch(e){}
var moved=false;['wheel','touchstart','keydown','mousedown'].forEach(function(ev){addEventListener(ev,function(){moved=true},{passive:true,once:true})});
function go(){if(moved)return;var h=location.hash.slice(1),el=h&&h!=='top'&&document.getElementById(h);
if(el){el.scrollIntoView({block:'start',behavior:'instant'});return;}
window.scrollTo({top:0,left:0,behavior:'instant'});var t=document.getElementById('top')||document.body.firstElementChild;if(t&&t.scrollIntoView)t.scrollIntoView({block:'start',behavior:'instant'});}
go();
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);
addEventListener('load',function(){go();[150,400,900,1600].forEach(function(ms){setTimeout(go,ms)});});
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(go);
if(window.ResizeObserver){var n=0,ro=new ResizeObserver(function(){if(++n>20||moved){ro.disconnect();return;}go();});ro.observe(document.body);setTimeout(function(){ro.disconnect()},3000);}
addEventListener('pageshow',function(e){if(e.persisted){moved=false;go();}});})();
</script>"""

# ---------- 検索・AI向けの情報（説明文、OGP、構造化データ、サイトマップ） ----------
import json, re, datetime, glob, urllib.parse
BASE = 'https://exnet.biz/'
SITE_NAME = '株式会社エクスネット'
SEO = {'crumbs': None, 'faqs': []}
PAGES = []   # サイトマップに載せるページ
COLUMNS = {}  # コラム記事（column-*.html）。記事ごとに下で登録する
# トップの検索結果・共有用の説明文。会社データ（構造化データ・llms.txt）は DESC['index.html'] のくわしい文を使う
TOP_META = '株式会社エクスネットは、AI導入による経営の改善支援と、マーケティングの伴走支援を行う会社です。AI経営改善では、経営者が本来の仕事に使える時間をつくります。マーケティング支援では、講座・コンサルティング・士業などの商品・サービスが、必要な人に届くまでの流れを整えます。2011年創業。'
DESC = {
    'index.html': '株式会社エクスネットは、AI導入による経営の改善支援と、マーケティングの伴走支援を行う会社です。AI経営改善では、日々の作業をAIに任せて経営者が本来の仕事に使える時間をつくり、売上と利益の改善につなげます。マーケティング支援では、講座・スクール・コンサルティング・士業など、個別相談・面談で高単価の商品・サービスを販売する事業者を、広告の数字だけでなく、面談で決まる件数から見直します。2011年創業。',
    'service.html': 'エクスネットのマーケティング支援は、講座・スクール・コンサルティング・士業など、個別相談・面談で高単価の商品・サービスを販売する事業者向けのサービスです。伴走型と伴走＋実務型の2つの入り方、支援の進め方、最初の2週間でお渡しするものをご紹介します。',
    'course.html': '講座・スクール・コンサルティングなど、個別相談で販売する高単価の商品の売上を、広告より先に、面談で決まる件数から見直す伴走支援です。ご相談に来られた会社のうち、面談の数か決まる件数を数字で答えられた会社は3社に1社でした。依頼先を選ぶときの5つの確認点にもお答えします。',
    'price.html': 'エクスネットの伴走支援の料金と契約条件です。月額、増えた売上にだけいただく成果報酬、契約期間、広告代理店の手数料との違いをまとめています。',
    'approach.html': '広告より先に商談を見る。エクスネットが、高単価の商品・サービスの売上を伸ばすときに、商談と導線のどこから手を付けるかという考え方をお伝えします。',
    'company.html': 'AI導入による経営の改善支援と、マーケティングの伴走支援を行う株式会社エクスネットの会社概要と沿革、代表のご紹介です。2011年に名古屋で創業し、現在は東京都千代田区麹町に本社を置いています。',
    'mission.html': '株式会社エクスネットの存在意義、使命、目指す姿と、仕事で大切にしている4つのことをまとめています。ご一緒する前に、どう判断する会社かを確かめていただくためのページです。',
    'message.html': '株式会社エクスネット代表取締役 猪飼智弘のメッセージです。経営者の方に、本当に必要な仕事へ集中できる時間を取り戻していただきたいと考える理由を、自分の事業での経験からお話しします。',
    'case.html': 'エクスネットのお客様の事例と、弊社自身の取り組みの記録です。経理や打ち合わせ前の確認をAIに任せて減った時間、面談に来てくださった割合やご成約の数などを、実数で掲載しています。',
    'case-edu.html': '高単価の教育サービスの事例です。6ヶ月のご支援で、予約した面談に来てくださる割合が31.3%から63.2%になりました。6ヶ月の売上の合計は1,206万円です。',
    'case-exnet-btob.html': 'エクスネット自身の高単価サービスの数字です。2025年度、1つの商品で面談95件からご成約13件、売上1,602万円になった流れを公開しています。',
    'case-exnet-form-dm.html': 'エクスネット自身の営業の記録です。843通の問い合わせフォーム営業から、面談11件・ご成約2件につながった流れと数字を公開しています。',
    'download.html': 'エクスネットのサービス資料のご請求ページです。マーケティング支援の進め方と、料金・契約の条件を図解入りの1冊にまとめたPDFを、メールですぐにご案内します。',
    'contact.html': 'エクスネットのマーケティングの無料相談（オンライン45分）のお申し込みページです。お名前などをご入力のうえ日時を選ぶと、その場で予約が確定します。',
    'privacy.html': '株式会社エクスネットのプライバシーポリシーです。',
    'dx.html': '株式会社エクスネットのDX戦略です。社内の作業をデータとAIに任せ、空いた時間で人に会いに行くための、施策・体制・環境・指標をまとめています。',
    'security.html': '株式会社エクスネットの情報セキュリティ基本方針です。経営者の責任、社内体制、情報資産の保護、委託先の管理、生成AIの利用、法令の遵守、事故への対応、継続的な改善について定めています。',
}
ORG = {
    '@type': 'Organization', '@id': BASE + '#org', 'name': SITE_NAME, 'alternateName': ['エクスネット', 'Exnet Co., Ltd.'],
    'url': BASE, 'email': 'info@exnet.biz', 'telephone': '+81-3-6262-1694', 'foundingDate': '2011-06',
    'logo': BASE + 'logo-square.png',   # 正方形 1024px（検索エンジンのロゴは112px以上・正方形が目安）
    'knowsAbout': ['AI経営改善', 'AI導入による経営の改善支援', '中小企業の業務へのAI導入', '面談の3つの数字（来場率・成約率・決まらなかった方のその後）', '個別相談・面談の成約率', '面談の来場率（着座率）', '高単価の商品・サービスの販売', '講座・スクール・コンサルティングの販売導線', '商談までの導線設計', 'マーケティングの伴走支援', 'LINE・メールの配信設計', 'Web広告の運用'],
    'description': DESC['index.html'],
    'address': {'@type': 'PostalAddress', 'postalCode': '102-0083', 'addressRegion': '東京都', 'addressLocality': '千代田区',
                'streetAddress': '麹町1-4-4 ZENITAKA ANNEX', 'addressCountry': 'JP'},
    'founder': {'@id': BASE + 'message.html#ikai'},
    # 法人番号（国税庁で確認済み）。名前の似た別会社「株式会社エックスネット（XNET、新宿区）」と取り違えられないための印
    'legalName': '株式会社エクスネット',
    'identifier': {'@type': 'PropertyValue', 'propertyID': '法人番号', 'value': '3180001101495'},
    # 所属団体（東京商工会議所の会員。リンクは東商の決まりでトップページへ・別ウィンドウ。設置したURLを広報部へ連絡する）
    'memberOf': {'@type': 'Organization', 'name': '東京商工会議所', 'url': 'https://www.tokyo-cci.or.jp/'},
    # 外部の会社ページ（住所・事業内容が最新のものだけ。古い情報のページは入れない）
    'sameAs': ['https://www.value-press.com/corporation/35898',
               'https://www.houjin-bangou.nta.go.jp/henkorireki-johoto.html?selHouzinNo=3180001101495'],
}
PERSON = {'@type': 'Person', '@id': BASE + 'message.html#ikai', 'name': '猪飼 智弘', 'alternateName': 'Tomohiro Ikai',
          'jobTitle': '代表取締役', 'worksFor': {'@id': BASE + '#org'}, 'image': BASE + 'ikai.webp', 'url': BASE + 'message.html',
          # 代表本人の公式アカウント（AI検索が同じ人物だと結びつけるための印）。会社のアカウントは ORG に足す
          'sameAs': ['https://note.com/exnet', 'https://x.com/ikaitomohiro', 'https://www.instagram.com/ikai_tomohiro/', 'https://www.facebook.com/ikaitomohiro',
                     'https://www.amazon.co.jp/stores/author/B077GYJVY8']}

def strip_tags(t): return re.sub(r'<[^>]+>', '', t).strip()

def seo_head(fname, title, noindex):
    url = BASE + ('' if fname == 'index.html' else fname.removesuffix('index.html'))   # ai/index.html → https://exnet.biz/ai/
    desc = TOP_META if fname == 'index.html' else DESC.get(fname, '')
    out = []
    if desc: out.append(f'<meta name="description" content="{desc}">')
    if noindex: out.append('<meta name="robots" content="noindex">')
    out += [f'<link rel="canonical" href="{url}">',
            f'<meta property="og:title" content="{title}">', f'<meta property="og:description" content="{desc}">',
            f'<meta property="og:url" content="{url}">', f'<meta property="og:type" content="{"website" if fname == "index.html" else "article"}">',
            f'<meta property="og:site_name" content="{SITE_NAME}">', '<meta property="og:locale" content="ja_JP">',
            f'<meta property="og:image" content="{BASE}ogp.png">', '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">', '<meta name="twitter:card" content="summary_large_image">']
    graph = []
    if fname == 'index.html':
        graph += [ORG, PERSON, {'@type': 'WebSite', '@id': BASE + '#site', 'url': BASE, 'name': SITE_NAME, 'inLanguage': 'ja', 'publisher': {'@id': BASE + '#org'}}]
    elif fname in ('company.html', 'message.html'):
        graph += [ORG, PERSON]
    if fname == 'service.html':
        graph.append({'@type': 'Service', 'name': '伴走支援（伴走型／伴走＋実務型）', 'serviceType': 'マーケティング支援',
                      'provider': {'@id': BASE + '#org'}, 'areaServed': 'JP', 'description': DESC['service.html'], 'url': url})
    if fname == 'ai-keiei.html':   # サービスとしての定義と、名前の意味。定義の文はページの冒頭と同じ（KEIEI_DEF）
        graph += [ORG, PERSON]
        graph.append({'@type': 'Service', '@id': url + '#service', 'name': 'AI経営改善', 'serviceType': 'AI導入による経営の改善支援',
                      'provider': {'@id': BASE + '#org'}, 'areaServed': 'JP', 'description': DESC['ai-keiei.html'], 'url': url,
                      'audience': {'@type': 'BusinessAudience', 'audienceType': '中小企業の経営者'}})
        graph.append({'@type': 'DefinedTerm', '@id': url + '#term', 'name': 'AI経営改善', 'description': KEIEI_DEF, 'url': url,
                      'inDefinedTermSet': {'@type': 'DefinedTermSet', 'name': 'エクスネットの考え方', 'url': BASE + 'approach.html'}})
    if fname == 'course.html':
        graph += [ORG]
        graph.append({'@type': 'Service', 'name': '講座・スクール・コンサルティングの販売導線の伴走支援', 'serviceType': 'マーケティング支援',
                      'provider': {'@id': BASE + '#org'}, 'areaServed': 'JP', 'description': DESC['course.html'], 'url': url,
                      'audience': {'@type': 'BusinessAudience', 'audienceType': '講座・スクール・コンサルティングなど、個別相談や説明会で高単価の商品を販売する事業者'}})
    if fname in COLUMNS:
        c = COLUMNS[fname]
        graph += [ORG, PERSON]
        graph.append({'@type': 'Article', 'headline': c['title'], 'description': desc, 'datePublished': c['date'], 'dateModified': c['updated'],
                      'author': {'@id': PERSON['@id']}, 'publisher': {'@id': BASE + '#org'}, 'image': BASE + 'ogp.png',
                      'mainEntityOfPage': url, 'inLanguage': 'ja'})
    if fname == 'three-numbers.html':   # 名前のついた考え方。AIが「誰の考え方か」を結びつけられるように、用語と記事の両方で示す
        graph += [ORG, PERSON]
        graph.append({'@type': 'DefinedTerm', 'name': '面談の3つの数字', 'description': strip_tags(THREE_DEF), 'url': url,
                      'inDefinedTermSet': {'@type': 'DefinedTermSet', 'name': 'エクスネットの考え方', 'url': BASE + 'approach.html'}})
        graph.append({'@type': 'Article', 'headline': '面談の3つの数字', 'description': desc, 'datePublished': '2026-12-26', 'dateModified': '2026-12-26',
                      'author': {'@id': PERSON['@id']}, 'publisher': {'@id': BASE + '#org'}, 'image': BASE + 'ogp.png',
                      'mainEntityOfPage': url, 'inLanguage': 'ja', 'articleSection': '考え方'})
    if fname.startswith('case-'):   # 事例も記事として扱い、数字の出どころ（会社と代表）を結びつける
        graph += [ORG, PERSON]
        graph.append({'@type': 'Article', 'headline': title.rsplit('｜', 1)[0], 'description': desc, 'datePublished': '2026-10-17', 'dateModified': '2026-10-17',
                      'author': {'@id': PERSON['@id']}, 'publisher': {'@id': BASE + '#org'}, 'image': BASE + 'ogp.png',
                      'mainEntityOfPage': url, 'inLanguage': 'ja', 'articleSection': '事例'})
    if SEO['crumbs']:
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': strip_tags(l), **({'item': BASE + ('' if h == 'index.html' else h)} if h else {'item': url})}
            for i, (l, h) in enumerate(SEO['crumbs'])]})
    if SEO['faqs']:
        graph.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': strip_tags(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(a)}} for q, a in SEO['faqs']]})
    if graph:
        out.append('<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False) + '</script>')
    SEO['crumbs'], SEO['faqs'] = None, []
    if not noindex: PAGES.append(url)
    return '\n'.join(out)

# 検索結果に出るタイトル。お客さんが検索する言葉（高単価・個別相談・成約率・成果報酬）を入れる
TITLES = {
    'message.html': '代表メッセージ｜代表取締役 猪飼智弘',
    'service.html': 'マーケティング支援｜高単価の商品・サービスの成約率から上げる伴走支援',
    'mission.html': 'PMVV｜エクスネットが大事にしていること',
    'course.html': '講座・スクールの販売導線を、個別相談の成約率から見直すマーケティング支援',
    'price.html': 'マーケティング支援の料金と契約｜月額と成果報酬',
    'approach.html': '考え方｜高単価の商品・サービスは、広告より先に個別相談・商談から',
    'case.html': '事例｜経理のAI化と、面談・ご成約の数字の記録',
    'case-edu.html': '面談に来てくださる割合が倍に｜高単価の教育サービスの事例',
    'case-exnet-btob.html': '面談95件からご成約13件・売上1,602万円｜高単価サービスの事例',
    'case-exnet-form-dm.html': '問い合わせフォーム営業の効果｜843通から面談11件・ご成約2件',
}

GA4_ID = 'G-6TWGWMNKEK'          # GA4 プロパティ「exnet.biz コーポレートサイト」
CLARITY_ID = 'yz19bttupo'        # Clarity プロジェクト「exnet.biz コーポレートサイト」
def analytics(fname):
    lead = {'thanks-download.html': 'download', 'thanks-contact.html': 'contact'}.get(fname)
    # おとりの欄で止めた送信（#hp 付きで来る）は申し込みに数えず、form_blocked として別に数える
    ev = f"if(location.hash==='#hp')gtag('event','form_blocked',{{form:'{lead}'}});else gtag('event','generate_lead',{{form:'{lead}'}});" if lead else ''
    return (f'\n<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>'
            f"\n<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA4_ID}');{ev}</script>"
            f'\n<script>(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window,document,"clarity","script","{CLARITY_ID}");</script>')

# 見出しを文節で折り返す（12-29）：iPhone の Safari 系は word-break: auto-phrase が使えず、「売／上」のように言葉の途中で折れる。
# 文節の切れ目に <wbr> を入れ、site.css の keep-all と組み合わせる。切れ目の判定は BudouX の日本語モデル（vendor/budoux、Apache-2.0）
_BX = json.load(open(os.path.join(HERE, 'vendor', 'budoux', 'ja.json')))
_BX_BASE = -sum(sum(g.values()) for g in _BX.values()) * 0.5
def _phrase_breaks(t):
    out = set()
    for i in range(1, len(t)):
        g = lambda a, b: t[i + a:i + b] if i + a >= 0 and i + b <= len(t) else ''
        f = {'UW1': g(-3, -2), 'UW2': g(-2, -1), 'UW3': g(-1, 0), 'UW4': g(0, 1), 'UW5': g(1, 2), 'UW6': g(2, 3),
             'BW1': g(-2, 0), 'BW2': g(-1, 1), 'BW3': g(0, 2), 'TW1': g(-3, 0), 'TW2': g(-2, 1), 'TW3': g(-1, 2), 'TW4': g(0, 3)}
        if _BX_BASE + sum(_BX.get(k, {}).get(v, 0) for k, v in f.items() if v) > 0: out.add(i)
    edges = [0, *sorted(out), len(t)]   # 9文字以上つながる言葉は、カタカナの前後と → × の後でも切れるようにする（スマホの幅に収めるため）
    for x, y in zip(edges, edges[1:]):
        if y - x >= 9: out |= {x + m.end(1) for m in re.finditer(r'(?=([^ァ-ヶー、。・（「](?=[ァ-ヶ])|[ァ-ヶー](?=[一-龥])|[→×]))', t[x:y])}
    return out
def phrase_headings(html):
    def one(m):
        parts = re.split(r'(<[^>]+>|&[#\w]+;)', m[2])
        text = ''.join('\uffff' if p.startswith('&') else '' if p.startswith('<') else p for p in parts)
        br, n, out = _phrase_breaks(text), 0, []
        for p in parts:
            if p.startswith('<'): out.append(p); continue
            if p.startswith('&'): n += 1; out.append(p); continue
            for c in p:
                if n in br and not c.isspace() and text[n - 1] not in ' \n' and not (out and out[-1] in ('<wbr>', '<br>')): out.append('<wbr>')
                out.append(c); n += 1
        return m[1] + ''.join(out) + m[3]
    a, sep, b = html.partition('<main>')
    b, sep2, c = b.partition('</main>')
    return a + sep + re.sub(r'(<h[1-4][^>]*>)(.*?)(</h[1-4]>)', one, b, flags=re.S) + sep2 + c

def doc(fname, title, body, cur=None, lp=False, extra_js='', fcta_skip=None, simple=False):
    full_title = 'エクスネット｜AI導入による経営の改善支援・マーケティングの伴走支援' if fname == 'index.html' else f'{TITLES.get(fname, title)}｜{SITE_NAME}'
    head = (f'<title>{full_title}</title>\n' + seo_head(fname, full_title, fname.startswith(('thanks-', 'test-')) or fname in ('404.html', 'material.html', 'ai/shindan.html')) +
            '\n<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="icon" href="favicon.svg" type="image/svg+xml">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<link rel="stylesheet" href="site.css?v=' + CSS_VER + '">')
    if not os.environ.get('SITE_ARTIFACT'): head += analytics(fname)   # プレビューでは計測しない
    if lp:
        inner = f'<div class="ex-root" id="top"><header class="lp-head"><span class="ex-header__logo"><a href="index.html" aria-label="エクスネット トップへ">{logo("lg-lp")}</a></span></header>\n<main>{body}</main>\n<footer class="lp-foot">© Exnet Co., Ltd.</footer></div>{TOP_JS}{extra_js}'
    elif fname in ('ai/index.html', 'ai-keiei.html'):   # AI導入支援：共通のメニューを付ける（12-29 代表）。下の相談の帯はページの中にあるので付けない
        inner = f'<div class="ex-root" id="top">{header(cur)}\n<main>{body}</main>\n{FOOTER}</div>{TOP_JS}{MENU_JS}{extra_js}'
    elif simple:   # 診断の結果（/ai/shindan.html）：ヘッダーはロゴだけ、下は通常のフッター（会社の住所とサイトマップ）
        inner = f'<div class="ex-root" id="top"><header class="lp-head"><span class="ex-header__logo"><a href="index.html" aria-label="エクスネット トップへ">{logo("lg-lp")}</a></span></header>\n<main>{body}</main>\n{FOOTER}</div>{TOP_JS}{extra_js}'
    else:
        inner = f'<div class="ex-root" id="top">{header(cur)}\n<main>{body}</main>\n{TOP_CTA if fname == 'index.html' else TOP_CTA.replace('utm_source=exnet_top', 'utm_source=exnet_company') if cur == 'company' else foot_cta(fcta_skip)}\n{FOOTER}</div>{TOP_JS}{MENU_JS}{extra_js}'
    if fname == 'index.html' and os.environ.get('SITE_ARTIFACT'):   # Artifact 公開用：doctype などは公開時に付く
        html = head + '\n' + inner
    else:
        html = f'<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n{head}\n</head><body>\n{inner}\n</body></html>'
    if fname == 'ai-keiei.html': html = html.replace(AI_BOOK, AI_KEIEI_BOOK)   # 共通ヘッダーのボタンも、このページからの申し込みとして数える
    if '/' in fname:   # フォルダの中のページ（ai/index.html）：サイト直下からの相対パスで書いた href・src を、1つ上からの形に直す
        html = re.sub(r'((?:href|src|srcset|poster)=")(?!https?:|/|#|mailto:|tel:|data:|\.\./)', r'\1../', html)
        os.makedirs(os.path.dirname(os.path.join(OUT, fname)), exist_ok=True)
    if not fname.startswith('keiri/'): html = phrase_headings(html)
    open(os.path.join(OUT, fname), 'w').write(html)

def crumb(items, navy=False):
    SEO['crumbs'] = items
    li = ''.join(f'<li><a href="{h}">{l}</a></li>' if h else f'<li>{l}</li>' for l, h in items)
    return f'<ol class="ex-crumb{" ex-crumb--on-navy" if navy else ""}" aria-label="パンくずリスト">{li}</ol>'

def hero(items, h1, lead, buttons=True):
    b = ('<div class="ex-hero__cta"><a class="ex-btn ex-btn--on-navy" href="download.html">資料請求<span class="ex-arrow">→</span></a>'
         '<a class="ex-btn ex-btn--on-navy-fill" href="contact.html">無料相談<span class="ex-arrow">→</span></a></div>') if buttons else ''
    return f'<section class="ex-hero"><div class="wrap--header">{crumb(items, True)}<div class="ex-hero__body"><h1>{h1}</h1><p>{lead}</p>{b}</div></div></section>'

def phead(items, label, h1, lead, buttons=True):
    b = ('<div class="ex-phead__cta"><a class="ex-btn ex-btn--secondary" href="download.html">資料請求<span class="ex-arrow">→</span></a>'
         '<a class="ex-btn ex-btn--primary" href="contact.html">無料相談<span class="ex-arrow">→</span></a></div>') if buttons else ''
    return f'<section class="ex-phead"><div class="wrap--header">{crumb(items)}</div><div class="ex-phead__body"><div class="ex-phead__label">{label}</div><h1>{h1}</h1><p>{lead}</p>{b}</div></section>'

def rule(t, left=False): return f'<h2 class="ex-ctitle ex-ctitle--rule{" ex-ctitle--left" if left else ""}"><span>{t}</span></h2>'
def dash(t, left=False): return f'<h2 class="ex-ctitle ex-ctitle--dash{" ex-ctitle--left" if left else ""}"><span>{t}</span></h2>'
def numh(n, sub, title, tag='h3'):
    return f'<div class="ex-numh"><span class="ex-numh__num">{n}</span><div><div class="ex-numh__sub">{sub}</div><{tag} class="ex-numh__title">{title}</{tag}></div></div>'
def ov_table(rows):
    seen, out = set(), []
    for k, v in rows:
        if k in seen: continue
        seen.add(k); out.append(f'<tr><th>{k}</th><td>{v}</td></tr>')
    return '<table class="tbl-ov"><tbody>' + ''.join(out) + '</tbody></table>'

def faq(items):
    SEO['faqs'] += items
    return '<div class="ex-faq">' + ''.join(
        f'<div class="ex-faq__item"><div class="ex-faq__q"><span class="ex-faq__badge">Q</span><p>{q}</p></div>'
        f'<div class="ex-faq__a"><span class="ex-faq__badge">A</span><p>{a}</p></div></div>' for q, a in items) + '</div>'
def ph(label, cls=''): return f'<div class="ph {cls}" role="img" aria-label="{label}（仮）">{label}<br>（写真が届いたら差し替え）</div>'
def photo(cap=True):
    fc = '<figcaption><b>TOMOHIRO IKAI</b>代表取締役 猪飼 智弘</figcaption>' if cap else ''
    return f'<figure class="portrait"><span class="portrait__frame"><img src="ikai.webp" alt="代表取締役 猪飼 智弘" width="330" height="330"></span>{fc}</figure>'

# ---------- 写真の代わりの図版（線と数字だけで描く。中身はすべて原稿にある事実） ----------
def fig_order(cls=''):
    st = [('01', 'ご商談の改善', 'すぐ〜1ヶ月'), ('02', '受け皿の設置', 'その日から蓄積'), ('03', 'ハウスリストの活用', 'リストが育ってから'), ('04', '広告でリードを足す', '1〜3ヶ月')]
    items = ''.join(f'<li class="{"is-first" if i == 0 else ""}"><span class="fig-order__n">{n}</span><b>{t}</b><small>{w}</small></li>' for i, (n, t, w) in enumerate(st))
    return f'<figure class="fig fig-order {cls}" aria-label="手を入れる順番"><figcaption class="fig__cap">手を入れる順番</figcaption><ol>{items}</ol><p class="fig__foot">広告は最後。先に、いまある面談で決まる件数を増やします。</p></figure>'
def fig_same():
    return ('<figure class="fig fig-same" aria-label="同じ広告費、同じ面談の数でも"><figcaption class="fig__cap">変えるのは、ここだけ</figcaption>'
            '<dl><div><dt>広告費</dt><dd>同じ</dd></div><div><dt>面談の数</dt><dd>同じ</dd></div><div class="is-key"><dt>決まる件数</dt><dd>増やす</dd></div></dl></figure>')
def fig_fee():
    return ('<figure class="fig fig-fee" aria-label="成果報酬の率"><figcaption class="fig__cap">その月に増えた売上に対する率</figcaption>'
            '<ul><li style="--h:100%"><span class="fig-fee__bar"></span><b>20%</b><small>300万円まで</small></li>'
            '<li style="--h:50%"><span class="fig-fee__bar"></span><b>10%</b><small>300万〜1,000万円の部分</small></li>'
            '<li style="--h:25%"><span class="fig-fee__bar"></span><b>5%</b><small>それを超える部分</small></li></ul>'
            '<p class="fig__foot">増えた売上が大きくなるほど、率は下がります。</p></figure>')
def fig_record(title='毎週の記録'):
    rows = [('仮説', ''), ('試したこと', ''), ('数字', ''), ('分かったこと', ''), ('次にやること', ''), ('お約束の状況', '')]
    return (f'<figure class="fig fig-record" aria-label="{title}"><figcaption class="fig__cap">{title}<span>第◯週</span></figcaption>'
            + '<dl>' + ''.join(f'<div><dt>{r}</dt><dd><i></i><i></i></dd></div>' for r, _ in rows) + '</dl></figure>')
def fig_funnel(st=None, label='843通から2件のご成約まで'):
    st = st or [('843', '通', '送付'), ('27', '件', '資料請求'), ('11', '件', '面談'), ('2', '件', 'ご成約')]
    return (f'<figure class="fig fig-funnel" aria-label="{label}"><ol style="grid-template-columns:repeat({len(st)},1fr)">'
            + ''.join(f'<li><b>{n}<small>{u}</small></b><span>{l}</span></li>' for n, u, l in st) + '</ol></figure>')
def fig_change(before, after, unit, label, when=('開始時', '期間中')):
    u = f'<small>{unit}</small>' if unit else ''
    plain = lambda v: re.sub(r'<[^>]+>', '', v)
    return (f'<figure class="fig fig-change" aria-label="{label} {plain(before)}{unit}から{plain(after)}{unit}へ"><div class="fig-change__row">'
            f'<div><b>{before}{u}</b><span>{when[0]}</span></div><i aria-hidden="true">→</i>'
            f'<div class="is-after"><b>{after}{u}</b><span>{when[1]}</span></div></div><p class="fig__foot">{label}</p></figure>')
def fig_total(num, unit, label, foot=''):
    # foot があるときは、label を数字のすぐ下に、foot を2行目に置く（fig_change と同じ2段）
    return (f'<figure class="fig fig-change fig-total{" fig-total--2" if foot else ""}" aria-label="{label} {num}{unit}{"、" + foot if foot else ""}"><div class="fig-change__row"><div class="is-after"><b>{num}<small>{unit}</small></b>'
            f'{"<span>" + label + "</span>" if foot else ""}</div></div><p class="fig__foot">{foot or label}</p></figure>')
def case_card(href, img, svc, cat, title, aside, tag):
    return (f'<a class="ex-ccard" href="{href}"><div class="ex-ccard__img">{img}</div>'
            f'<div class="ex-ccard__cat"><span class="ex-pill">{svc}</span><span class="ex-ccard__own">{cat}</span></div><{tag} class="ex-ccard__title">{title}</{tag}>'
            f'<div class="ex-ccard__aside">{aside}</div></a>')
def case_cards(tag, n=5):
    '''事例のカード。トップ（n=3）と事例一覧（全件）で同じものを使う。打ち合わせ前の確認の事例は、事例一覧だけに載せる。AI導入の数字は DX戦略のページで公表している値（代表の申告）。'''
    own = '弊社自身の取り組み'
    cards = [
        ('column-keiri-ai.html', fig_change('<small>まる</small>1<small>日</small>', '<small>約</small>10<small>分</small>', '', '毎月の経理に、代表が使う時間', ('以前', 'いま')), 'AI経営改善', own,
         '毎月の経理をAIに任せ、代表が使う時間がまる1日から約10分に', '時点：2026年12月（時間は代表の申告）<br>代表の作業：ログインと、試算表の確認'),
        ('column-meeting-minutes-ai.html', fig_change('2〜3<small>時間</small>', '<small>約</small>5<small>分</small>', '', '打ち合わせ前の確認と整理に、代表が使う時間', ('以前（かかるとき）', 'いま')), 'AI経営改善', own,
         'ご支援中のお客様との打ち合わせ前の確認を、AIがまとめるカルテ1枚で約5分に', '時点：2026年12月（時間は代表の申告）<br>代表の作業：カルテを読む'),
        # トップは月間ROASを見せる（12-29 代表の指示）。面談に来てくださる割合は、事例一覧と事例のページに載せる
        ('case-edu.html', fig_change('90', '466', '%', '月間ROAS（広告費に対する売上）', ('開始時', '最も高かった月')), 'マーケティング', 'お客様の事例',
         '高単価BtoC教育サービスで、<span style="white-space:nowrap">月間ROASを</span>90%から466%まで大幅改善', '期間：6ヶ月<br>面談に来てくださる割合：31.3%から63.2%に') if n == 3 else
        ('case-edu.html', fig_change('31.3', '63.2', '%', '予約した面談に、来てくださった割合'), 'マーケティング', 'お客様の事例',
         '高単価の教育サービスで、面談に来てくださる割合が31.3%から63.2%に', '期間：6ヶ月<br>売上：1,206万円（ご成約17件）'),
        # トップは売上だけを見せる（12-29 代表の指示）。面談・ご成約の件数は、事例一覧と事例のページに載せる
        ('case-exnet-btob.html', fig_total('1,602', '万円', '1商材の売上', 'ROAS 約854%（広告費に対する売上）'), 'マーケティング', own,
         '弊社自身の高単価サービスで、<span style="white-space:nowrap">1商材の売上1,602万円、</span><span style="white-space:nowrap">ROAS約854%</span>', '期間：2025年度<br>広告費：約188万円') if n == 3 else
        ('case-exnet-btob.html', fig_funnel(FUN_BTOB, '面談の予約125件からご成約13件まで'), 'マーケティング', own,
         '弊社自身の高単価サービスで、面談95件からご成約13件、売上1,602万円', '期間：2025年度（1商材）<br>ご成約1件あたり平均：約123万円<br>広告費：約188万円'),
        ('case-exnet-form-dm.html', fig_funnel(), 'マーケティング', own,
         '843通の<span style="white-space:nowrap">問い合わせ</span>フォーム営業から、<wbr>面談11件・ご成約2件', '商品の単価：約50万円<br>導線：個別メッセージ → 資料請求 → 面談 → ご成約'),
    ]
    if n == 3: del cards[1]
    return ''.join(case_card(*c, tag) for c in cards[:n])
FUN_BTOB = [('125', '件', '面談の予約'), ('95', '件', '面談'), ('13', '件', 'ご成約')]

def toolbar(on_alt=False):
    """商談歩留まり試算ツールへの案内（トップ・サービス・コラム）"""
    return (f'<div class="ex-dlbar ex-dlbar--tool{" ex-dlbar--on-alt" if on_alt else ""}"><div><h3>いまの面談の取りこぼしを、<wbr>金額で見てみる</h3>'
            '<p>予約・面談・ご成約の数と平均単価を入れると、段階ごとの歩留まりが出ます。登録は不要です。</p></div>'
            '<a class="ex-btn ex-btn--secondary" href="sheet.html">商談歩留まり試算ツール<span class="ex-arrow">→</span></a></div>')

def dlbar():
    return ('<div class="ex-dlbar"><div><h3>サービスの内容と料金を、資料でご覧いただけます</h3><p>進め方、2つの入り方、料金と契約の条件をまとめています。</p></div>'
            '<a class="ex-btn ex-btn--primary" href="download.html">資料をダウンロード<span class="ex-arrow">→</span></a></div>')

REP_BIO = '''<ul>
<li>自社の経理や記録の作業をAIに任せた経験をもとに、中小企業のAI経営改善を支援</li>
<li>講座・スクール、コンサルティング、士業など、面談で高単価の商品・サービスを販売する事業者を、集客から成約まで伴走支援</li>
<li>自社講座の販売、パートナーと物販講座の集客と運営に携わる</li>
<li>2011年、名古屋でウェブ制作会社として株式会社エクスネットを創業</li>
<li>2023年、本社を東京都千代田区麹町へ移転</li>
</ul>'''

SYSTEMS = [('自動請求', '月次の請求と決済を自動で行う'), ('広告の事前審査', '広告を出す前に、表現や規約に触れる箇所がないかを確かめる'),
           ('発信の自動化', 'X と note への投稿を、品質の確認をはさんで自動で行う'), ('営業の文面づくり', '相手の状況に合わせた営業の文面を下書きする'),
           ('全体の監視', '上の仕組みが止まっていないかを見張り、止まったら直す')]

# お知らせ（新しい順に上へ足す）。
# (日付, 本文, 外部リンク or None, llms.txt「外部での紹介」に載せる見出し or None, 媒体名)
NEWS = [
    ('2026-12-28', '「Roots」に代表 猪飼のインタビュー（3本目）「広告の前に、いまある商談を見る。面談で売る会社の伴走支援」が掲載されました',
     'https://roots-media.net/interview/exnet3/', '広告の前に、いまある商談を見る。面談で売る会社の伴走支援｜株式会社エクスネット・猪飼智弘氏', 'Roots'),
    ('2026-12-25', '「Roots」に代表 猪飼のインタビュー（2本目）「『同じ方向を向いて』を仕組みにした、週次15分ミーティング」が掲載されました',
     'https://roots-media.net/interview/exnet2/', '「同じ方向を向いて」を仕組みにした、週次15分ミーティング｜株式会社エクスネット・猪飼智弘氏', 'Roots'),
    ('2026-12-24', '「Roots」に代表 猪飼のインタビュー（1本目）「規約を守っていても止まった。2023年、広告アカウント停止の日」が掲載されました',
     'https://roots-media.net/interview/exnet1/', '規約を守っていても止まった。2023年、広告アカウント停止の日｜株式会社エクスネット・猪飼智弘氏', 'Roots'),
    ('2026-12-24', '東京商工会議所「デジタルサービス検索ナビ」に、経理のAI導入支援「シワケさん」が掲載されました',
     'https://www.tokyo-cci.or.jp/digital-support/service-navi/detail/index.html?v=141', 'デジタルサービス検索ナビ：経理のAI導入支援「シワケさん」', '東京商工会議所'),
    ('2026-12-24', '東京商工会議所「東商 社長ネット」に代表 猪飼のプロフィールが掲載されました',
     'https://www.tokyo-cci.or.jp/shachonet/profile/2971.html', '東商 社長ネット：株式会社エクスネット 猪飼 智弘', '東京商工会議所'),
    ('2026-12-23', '「千代田区民ニュース」に代表 猪飼のインタビュー「価値ある挑戦を必要な人へ届ける」が掲載されました',
     'https://kumin.news/chiyoda/articles/1320003', '【 価値ある挑戦を必要な人へ届ける 】〜株式会社エクスネット 代表取締役 猪飼智弘さん〜', '千代田区民ニュース'),
    ('2026-12-18', '弊社の年末年始の休業は12月29日（火）から1月4日（月）までとなります。', None, None, None),
    ('2026-12-09', '「創業手帳」に代表 猪飼の専門家インタビュー「なぜ問い合わせが増えても売上が伸びない？契約が決まらない会社の共通点と改善策」が掲載されました',
     'https://sogyotecho.jp/exnet-ikai-professionalinterview/', 'なぜ問い合わせが増えても売上が伸びない？契約が決まらない会社の共通点と改善策', '創業手帳'),
    ('2026-12-09', '「カイシャノミカタ」に代表 猪飼のインタビュー「飲食業界からWebマーケティングの世界へ。創業15年、AI時代だからこそ大切にしたい「人とのつながり」。」が掲載されました',
     'https://best.indi-works.com/%e9%a3%b2%e9%a3%9f%e6%a5%ad%e7%95%8c%e3%81%8b%e3%82%89web%e3%83%9e%e3%83%bc%e3%82%b1%e3%83%86%e3%82%a3%e3%83%b3%e3%82%b0%e3%81%ae%e4%b8%96%e7%95%8c%e3%81%b8%e3%80%82%e5%89%b5%e6%a5%ad15%e5%b9%b4/',
     '飲食業界からWebマーケティングの世界へ。創業15年、AI時代だからこそ大切にしたい「人とのつながり」。', 'カイシャノミカタ'),
    ('2026-12-09', '「NOZOKURU」に代表 猪飼のインタビュー「毎週の伴走で数字を動かす。先生業×AIで挑む少数精鋭の集客支援」が掲載されました',
     'https://nozokuru.jp/exnet-tomohiro-ikai/', '株式会社エクスネット代表・猪飼智弘氏に聞く｜毎週の伴走で数字を動かす。先生業×AIで挑む少数精鋭の集客支援', 'NOZOKURU'),
    ('2026-11-10', 'プレスリリース「講座・コンサルの売上は面談のあとで決まる。商談記録を集計、面談の数を言えた会社は3社に1社」を配信しました',
     'https://www.value-press.com/pressrelease/384134', 'プレスリリース：講座・コンサルの売上は面談のあとで決まる。商談記録を集計、面談の数を言えた会社は3社に1社', 'ValuePress'),
    ('2026-10-17', 'コーポレートサイトをリニューアルしました', None, None, None),
]

# ====================================================================
# トップ
# ====================================================================
_tc = sorted((json.load(open(_p, encoding='utf-8')) for _p in sorted(glob.glob(os.path.join(HERE, 'columns', '*.json')))), key=lambda c: c.get('date', '2026-10-17'), reverse=True)
TOP_SERIES = '他社事例読み解き'   # 連載。リード文に「シリーズ名」が入っているコラムを連載として分ける
def top_cat(c): return '連載' if TOP_SERIES in c['lead'] else 'AI導入' if 'AI' in c['title'] else 'マーケティング'
def col_day(c): return c.get('date', '2026-10-17')
# 最初の画面のカード3枚は、連載「他社事例読み解き」の新しい3回。次の回を足すと自動で入れ替わる
def series_no(c):
    m = re.search(r'シリーズの(\d+)本目', c['lead']); return int(m[1]) if m else 0
TOP_CARDS = sorted((c for c in _tc if top_cat(c) == '連載'), key=lambda c: (series_no(c), col_day(c)), reverse=True)[:3]
def top_card(c):
    '''カードの画像は、文字だけで組む（アイコンやイラストは使わない）。題名の「｜」の後ろにある「」の言葉を出す。お客様の事例と読み違えられないよう、他社の名前は画像に出さない。'''
    t, _, sub = c['title'].partition('｜')
    q = re.search('「(.+?)」', sub); no = series_no(c)
    return (f'<a class="top-card" href="{c["fname"]}"><div class="top-card__img" aria-hidden="true"><span class="top-card__no">連載{f" <b>#{no:02d}</b>" if no else ""}</span><p>{q[1] if q else t}</p>{logo("lg-card" + str(TOP_CARDS.index(c)))}{circle()}</div>'
            f'<div class="top-card__body"><div class="top-card__meta"><span class="ex-pill ex-pill--on-navy">{TOP_SERIES}</span><time datetime="{col_day(c)}">{col_day(c).replace("-", ".")}</time></div><h2>{t}</h2></div></a>')
def top_cols():
    '''コラムの新しい3件（連載は最初の画面のカードに出すので除く）。題名は「｜」の前を見出し、後ろを補足にする。'''
    out = ''
    for c in [c for c in _tc if top_cat(c) != '連載'][:3]:
        t, _, sub = c['title'].partition('｜')
        out += (f'<a class="col-row" href="{c["fname"]}"><span class="col-date">{col_day(c).replace("-", ".")}</span>'
                f'<h3 class="col-row__t">{t}</h3>' + (f'<span class="col-row__l">{sub}</span>' if sub else '') + f'{circle()}</a>')
    return f'<div class="col-list mt-64">{out}</div>'
def top_news():
    '''お知らせの新しい3件。同じ掲載先が続くときは、いちばん新しい1件だけを出す。'''
    seen, picks = set(), []
    for n in NEWS:
        if n[4] and n[4] in seen: continue
        seen.add(n[4]); picks.append(n)
    ext = ' target="_blank" rel="noopener"'
    return '<ul class="ex-news top-news">' + ''.join(
        f'<li><time datetime="{d}">{d.replace("-", ".")}</time><a href="{u or "company.html#news"}"{ext if u else ""}>{t}</a></li>' for d, t, u, _, _ in picks[:3]) + '</ul>'
def top_feature(no, text, body): return f'<div class="ex-feature"><div class="ex-feature__num">{no}</div><div class="ex-feature__text">{text}</div><p>{body}</p></div>'
def top_row(label, href): return f'<a class="ex-row" href="{href}"><span>{label}</span>{circle()}</a>'
top = f'''
<section class="fv">
<div class="fv4 wrap wrap--fv">
<div class="fv4__photo">
<picture class="fv4__pics" aria-hidden="true"><source media="(max-width: 767px)" srcset="fv-sp.webp?v={FV_SP_VER}" width="1100" height="578"><img src="fv-pc.webp?v={FV_PC_VER}" alt="" width="1400" height="734"></picture>
<h1 class="fv4__title">価値ある挑戦を<br>必要な人に届けるために</h1>
</div>
<div class="fv4__card">
<p class="fv4__name">株式会社エクスネット</p>
<p class="fv4__lead"><span>2011年創業</span><br><span>AI導入による</span><span>経営の改善支援と、</span><span>マーケティングの</span><span>伴走支援を行う会社</span></p>
<div class="fv4__cta">{btn('お問い合わせ', '#inquiry', 'primary', 'ex-btn--section')}</div>
</div>
</div>
<div class="fv__band"><div class="wrap wrap--fv"><nav class="top-cards" aria-label="連載「{TOP_SERIES}」の新しい記事">
{''.join(top_card(c) for c in TOP_CARDS)}
</nav></div></div>
<div class="fv__band-low"></div>
</section>

<section class="sec"><div class="wrap">
<div class="ex-heading"><h2>サービス</h2><p><span>AI経営改善と</span><span>マーケティング、</span><span>2つのご支援を行っています。</span></p>
<p class="top-svc-lead"><span>AI経営改善では、</span><span>経営者が</span><span>本来の仕事に使える</span><span>時間をつくります。</span><br><span>マーケティング支援では、</span><span>商品やサービスが</span><span>必要な人に届くまでの</span><span>流れを整えます。</span></p></div>
<div class="panels">
<a class="ex-panel" href="ai-keiei.html"><div class="ex-panel__head"><h3>AI経営改善</h3>{circle()}</div>
<dl><dt>ご相談の例</dt><dd>日々の作業に追われ、人に会う時間や数字を見る時間がとれない</dd><dt>ご支援</dt><dd>日々のルーティン業務を見直し、AIに任せる形をつくり、空いた時間の使い道を決めることで、売上と利益の改善につなげます</dd></dl></a>
<a class="ex-panel" href="service.html"><div class="ex-panel__head"><h3>マーケティング支援</h3>{circle()}</div>
<dl><dt>ご相談の例</dt><dd>講座やコンサルティングの面談はあるのに、ご契約の件数が<span style="white-space:nowrap">安定しない</span></dd><dt>ご支援</dt><dd>いまあるご商談の見直しから始め、LINEや広告を使った集客まで、順に整えます</dd></dl></a>
</div>
</div></section>

<section class="sec bg-alt"><div class="wrap">
<div class="ex-heading"><h2>事例</h2><p><span>お客様の事例と、</span><span>弊社自身の</span><span>取り組みの記録です。</span></p></div>
<div class="cards mt-64 top-cases">{case_cards("h3", 3)}</div>
<p class="note mt-40">数字は各事例の実績で、同じ成果をお約束するものではありません。</p>
<div class="btn-row">{btn('事例一覧', 'case.html', 'secondary', 'ex-btn--section')}</div>
</div></section>

<section class="sec--lg"><div class="wrap">
<div class="ex-heading"><h2>特長</h2></div>
<div class="features">
{top_feature('01', '新しく足す前に、<br>いまあるものを見直す', '広告を増やす前にいまあるご商談を、AIを入れる前にいまの仕事の中身を、一緒に見直します。')}
{top_feature('02', '自社で確かめた<br>方法を使う', 'お渡しするやり方は、まず弊社で毎月使って確かめています。AIの活用も同じです。')}
{top_feature('03', 'やり方が、<br>お客様の社内に残る', '何を試し、何が分かったかを記録します。操作の手順だけでなく、判断の基準が残るようにします。')}
</div>
<div class="btn-row">{btn('考え方を見る', 'approach.html', 'secondary', 'ex-btn--section')}</div>
</div></section>

<section class="sec bg-alt"><div class="wrap">
<div class="ex-heading"><h2>コラム</h2><p><span>日々のご支援と、</span><span>自社での取り組みから</span><span>分かったことを</span><span>書いています。</span></p></div>
{top_cols()}
<div class="btn-row">{btn('コラム一覧', 'column.html', 'secondary', 'ex-btn--section')}</div>
</div></section>

<section class="sec"><div class="wrap">
<div class="ex-heading"><h2>お知らせ</h2></div>
{top_news()}
<div class="btn-row">{btn('お知らせ一覧', 'company.html#news', 'secondary', 'ex-btn--section')}</div>
</div></section>

<section class="sec bg-alt"><div class="wrap">
<div class="ex-heading"><h2>会社情報</h2><p>2011年設立、東京都千代田区</p></div>
<div class="rows rows--grid">
{top_row('会社概要', 'company.html')}{top_row('代表メッセージ', 'message.html')}
{top_row('PMVV', 'mission.html')}{top_row('DX戦略', 'dx.html')}
{top_row('情報セキュリティ基本方針', 'security.html')}
</div></div></section>
'''
doc('index.html', '', top, 'top')

# ====================================================================
# サービス
# ====================================================================
steps = [('01', 'ご商談の改善', 'すでにあるご面談の成約率を上げます。', 'すぐ〜1ヶ月', 'なし'),
         ('02', '受け皿の設置', 'いまの導線に、LINE登録などを1ステップ挟みます。これから入るリードが、御社のリストとして貯まり始めます。', 'その日から蓄積', 'なし（LP・UTAGEの新規構築が必要な場合は別途お見積り）'),
         ('03', 'ハウスリストの活用', '貯まったリストや、これまでに失注したお客様に、個別に働きかけます。一度決まらなかった方にも、時期を見てご連絡します。', 'リストが育ってから', 'なし'),
         ('04', '広告によるリード追加', '広告で、面談の数を増やします。流れが整ってから広告費を増やすので、成果が崩れにくくなります。', '1〜3ヶ月', '広告費（御社のご負担）')]
# 面談で実際に聞かれた質問から足したFAQ（llms.txt の「面談で聞かれたこと」にも載せる。LLMS_FAQ）
FAQ_BTOC = ('お客様が個人の方（BtoC）の事業でも、頼めますか。', 'はい。<a href="case-edu.html">事例</a>でご紹介している高単価の教育サービスも、個人のお客様向けの事業です。御社のお客様が法人か個人かより、面談で販売する高単価の商品・サービスかどうかを見ています。')
svc_faq = [
 ('依頼してから始めるまで、どのくらいかかりますか。', 'ご契約後、最初の2週間でご商談の確認と設計を行い、1ヶ月目から実施します。LPやUTAGEを新しく作る場合は、その制作期間が加わります。'),
 ('最初の2週間で、何をもらえますか。', '3つあります。現在のご商談（録画・トークスクリプト・資料のいずれか）を拝見してお渡しする、改善点3つまでの書面。受け皿（LINE登録など）の設計。そして、ご契約の前に書面で決めた成果報酬の対象になる経路（弊社が担当する経路）と、直近3ヶ月の数字を、改めて一緒に確かめた記録です。'),
 ('毎週の報告では、何を教えてもらえますか。', '毎週15分、オンラインでお会いして、仮説、試したこと、数字、分かったこと、次にやること、お約束の状況の6つをお伝えします。月末には代表の猪飼から30分、今月分かったこと、来月の最優先、続ける・変えるの判断をお伝えします。'),
 ('約束したことが間に合わないときは、どうなりますか。', '弊社がお約束したことは、期限と状況を毎週の報告に書きます。間に合わない・できないと分かった場合は、その時点でお知らせします。'),
 ('広告の予算が少なくても、引き受けてもらえますか。', 'はい。弊社はまず、すでにあるご商談の改善から入ります。広告を使わずに始める「ご商談から」の範囲もご用意しています。'),
 ('「ご商談から」と「集客から」は、何が違いますか。', 'どちらも、ご商談の改善・受け皿・ハウスリストの活用を含みます。「集客から」では、これに広告運用が加わり、広告費は御社のご負担です。弊社への月額は、どちらも同じです。'),
 ('複数の事業や商品を、同時にお願いできますか。', '同時には進めません。同時に進めると、どの施策が効いたのか分からなくなるためです。まず1つで数字をつくり、再現できることを確かめてから広げます。'),
 ('実際に手を動かすのは誰ですか。社員の方ですか、外部の方ですか。', '日々の実務は、伴走型では御社のご担当者様が、伴走＋実務型では弊社の実務担当者が行います。どちらの場合も、数字の判断と月末のレビューは代表の猪飼が担当します。'),
 ('個別相談（商談）を代わりに行ってもらえますか。', 'いいえ、弊社は商談の代行はしていません。お客様とお話しされるのは、経営者の方や御社のご担当者様です。弊社は、商談の録画やトークスクリプトを拝見して流れを整え、段階ごとの数字を一緒に見て、次に何を変えるかを決めます。'),
 ('外部の方が作業する場合、品質はどう確かめていますか。', '毎週の報告で、実施したことと数字を御社と同じ形で確認します。判断が要る点は代表が引き取り、月末のレビューで続ける・変えるを一緒に決めます。'),
 ('毎週の打ち合わせ以外に、チャットで相談できますか。', 'できます。'),
 FAQ_BTOC,
 ('どんな業種の実績がありますか。', 'スクール・講座、コンサルティング、士業など、面談で販売する高単価の商品・サービスが中心です。講座・スクールの方は、<a href="course.html">講座・スクール・コンサルティングの方へ</a>もご覧ください。'),
 ('どんな会社が向いていますか。', '面談で販売している、単価の高い商品・サービスをお持ちの会社です。目安は、販売単価30万円以上です。すでに面談の機会があり（広告は出していなくても構いません）、意思決定をされる方と直接やり取りできることを前提にしています。')]
service = f'''
{hero([('ホーム', 'index.html'), ('マーケティング支援', None)], '個別相談・商談の成約率から上げる、<br class="pc">マーケティングの伴走支援',
      '広告の成果は、面談のあとで決まります。だから広告を増やす前に、いまある面談で決まる件数から見直します。<br class="pc">受け皿、リスト、広告の順に御社のご担当者様と一緒に進め、そのやり方を御社の中に残します。')}
<section class="sec bg-alt"><div class="wrap">
{dash('集客の前に、<br>いまある商談を見直します')}
<div class="wrap--article prose" style="margin:0 auto;padding:0">
<p>すでに月に何件もの面談があるなら、広告を増やすより先に、その面談で決まる件数を増やすほうが売上は早く動きます。そのため最初に、いまある商談を一緒に見直します。そのうえで受け皿をつくり、貯まったリストに働きかけ、最後に広告で面談の数を増やします。</p>
</div>
<div class="mt-64">{toolbar(True)}</div></div></section>

<section class="sec" id="issues"><div class="wrap">
{rule('こんなことは、ありませんか')}
<ul class="issues" style="border:1px solid var(--line)">
<li>面談はあるのに、決まる件数が安定しない</li><li>広告の運用者が、手前の獲得単価しか見てくれない</li>
<li>失注したお客様に、その後なにもできていない</li><li>集客が紹介や一つのプラットフォーム頼みで、止まったら終わってしまう</li>
</ul>
<p class="issues-note note">※実際の商談で伺った言葉をもとにしています</p>
<div class="tri" aria-hidden="true"></div>
{dash('この順番で、一つずつ解いていきます')}
</div></section>

<section class="sec bg-alt" id="steps"><div class="wrap">
{rule('4つの打ち手')}
<p class="lead-c">効き始めるまでの目安とあわせて、手を付ける順に並べています。</p>
<div class="steps mt-40">{''.join(f'<div class="step">{numh(n, "打ち手 " + n, t)}<p>{d}</p><div class="meta"><span><b>効き始めるまで</b>　{w}</span></div></div>' for n, t, d, w, c in steps)}</div>
</div></section>

<section class="sec" id="ways"><div class="wrap">
{rule('入り方は2つあります')}
<p class="lead-c">違いは、日々の実務を誰が担うかです。どちらでも、設計と数字の判断は弊社が担います。</p>
<div class="tbl-wrap mt-40"><table class="tbl tbl--cmp">
<thead><tr><th></th><th>伴走型</th><th>伴走＋実務型</th></tr></thead><tbody>
<tr><th>実務をするのは</th><td>御社のご担当者様</td><td>弊社の実務担当者</td></tr>
<tr><th>弊社が担うこと</th><td>設計、数字の判断、改善のご提案</td><td>左に加えて、配信の修正、シナリオの差し替え、広告の運用と入稿</td></tr>
<tr><th>月額（税込）</th><td class="num">44,000円</td><td class="num">99,000円</td></tr>
<tr><th>向いている会社</th><td>社内にやり方を残したい会社、手を動かせるご担当者を1名決められる会社</td><td>社内に手を動かせる人がいない会社、広告まで任せたい会社</td></tr>
</tbody></table></div>
<p class="note mt-24">広告を使わない「ご商談から」でも始められます。月額は同じです。</p>
<div class="mt-40">{more('料金と契約の詳細', 'price.html')}</div>
</div></section>

<section class="sec bg-alt" id="flow"><div class="wrap">
{rule('進め方')}
<div class="tbl-wrap"><table class="tbl tbl--wide">
<thead><tr><th>時期</th><th>段階</th><th>内容</th></tr></thead><tbody>
<tr><td class="num">〜2週</td><th>ご商談の確認と設計</th><td>現在のご商談を拝見し、改善点を洗い出します。受け皿も設計します</td></tr>
<tr><td class="num">1ヶ月目</td><th>1つで検証</th><td>商談の改善を実施し、受け皿を実装します。集客から始める場合は、ここから広告を開始します</td></tr>
<tr><td class="num">2〜3ヶ月目</td><th>運転と改善</th><td>成約率の推移を見ながら調整します。3ヶ月目の月末に、残りの3ヶ月で何を続け、何を変えるかを一緒に決めます</td></tr>
<tr><td class="num">4ヶ月目〜</td><th>横展開</th><td>他の事業・商品へ広げます。リストが育った段階で、掘り起こしを始めます</td></tr>
</tbody></table></div>
<p class="lead-c mt-40">毎週15分の報告と、月末に代表との30分のレビューがあります。</p>
<div class="mt-40">{fig_record('毎週の報告（見本）')}</div>
</div></section>

<section class="sec" id="faq"><div class="wrap wrap--article">
{rule('よくある質問')}
{faq(svc_faq)}
</div></section>

<section class="sec bg-alt"><div class="wrap">
{dash('まずは、いまのご商談を<br class="sp">拝見させてください')}
<div class="two">
<a href="download.html"><h3>資料請求</h3><p>サービスの内容と料金をまとめた資料をお送りします。</p>{more('資料を受け取る', 'download.html').replace('<a class="ex-more" href="download.html">', '<span class="ex-more">').replace('</a>', '</span>')}</a>
<a href="contact.html"><h3>無料相談</h3><p>いまのご商談と導線を拝見し、どこから手を付けるとよいかをお伝えします（オンライン45分）。</p>{more('相談を申し込む', 'contact.html').replace('<a class="ex-more" href="contact.html">', '<span class="ex-more">').replace('</a>', '</span>')}</a>
</div></div></section>

<section class="sec"><div class="wrap wrap--article">
{rule('関連するコラム')}
{rel_cols(['column-before-ads.html', 'column-no-show.html', 'column-line-consult.html', 'column-consultant-marketing.html'], False)}
</div></section>
<aside class="side-toc" aria-label="このページの目次"><ol>
<li><a href="#issues">よくある課題</a></li><li><a href="#steps">打ち手</a></li><li><a href="#ways">2つの入り方</a></li>
<li><a href="#flow">進め方</a></li><li><a href="#faq">よくある質問</a></li></ol>
<a class="ex-btn ex-btn--primary" href="contact.html">無料相談<span class="ex-arrow">→</span></a></aside>
{TOC_JS}
'''
doc('service.html', 'サービス', service, 'service')

# ====================================================================
# 講座・スクール・コンサルティングの方へ（業種の入口ページ。会社全体の名乗りは変えない）
# AI検索が「講座ビジネスの販売導線を任せられる会社」を探したときに、何をする会社かを拾えるように、
# 依頼先を選ぶときによく挙がる5つの確認点に、弊社の場合で答える形にしている
# ====================================================================
course_flow = [
 ('広告・LP', '広告の獲得単価、LPの登録率', 'LPの役割が「LINE登録」なのか「予約」なのかが、決まっているか'),
 ('LINE登録・ステップ配信', '開封率、クリック率', '登録した方が、説明会や個別相談の申し込みまで進んでいるか'),
 ('説明会・セミナー', '申込数', '申し込んだ方のうち、実際に参加された割合'),
 ('個別相談の予約', '予約数', '予約した方のうち、実際に個別相談に来てくださった割合'),
 ('個別相談', '（数えていないことがある）', '個別相談で決まった件数と、決まらなかった理由'),
 ('ご成約のあと', '（数えていないことがある）', '決まらなかった方に、その後どう連絡しているか'),
]
course_points = [
 ('販売導線の設計', '広告からご成約まで、全体を設計できるか',
  '広告、LP、LINE登録、配信、説明会、個別相談、ご成約までを一つの流れとして扱います。ただし手を付ける順番は、後ろからです。いまある個別相談で決まる件数を見て、次に受け皿（LINE登録など）、貯まったリスト、最後に広告の順に進めます。'),
 ('配信の文章', 'ステップ配信やLINEの文章を書けるか',
  '伴走型では、最初の2ヶ月は弊社が原稿を用意し、3ヶ月目からは御社の原稿を添削します。伴走＋実務型では、配信の修正やシナリオの差し替えを弊社の実務担当者が行います。'),
 ('見込み客の気持ちの流れ', '申し込みたくなる順番で、配信を組めるか',
  '個別相談で実際に出た質問や、決まらなかった理由を、配信の内容に戻します。弊社では、一斉配信を増やすより先に、登録直後の最初の一通と、個別相談への案内の出し方から見直します。'),
 ('数字の見方', '登録率から成約率まで、段階ごとに見られるか',
  'LINE登録、説明会への参加、個別相談の予約、実際の個別相談、ご成約を、段階ごとに同じ形で数えます。毎週15分の報告で、どの段階で止まっているかを一緒に見ます。'),
 ('構築したあとの改善', '作って終わりにせず、直し続けられるか',
  '6ヶ月のご契約の中で、毎週の報告と、月末に代表と30分のレビューがあります。3ヶ月目の月末には、残りの3ヶ月で何を続け、何を変えるかを一緒に決めます。'),
]
course_faq = [
 ('ステップ配信はもう組んであります。作り直しになりますか。', 'いいえ、作り直しからは入りません。まず、説明会や個別相談に進んでいる割合と、個別相談で決まる件数を見て、直す場所を決めます。いまある配信は、生かせるかどうかから見ます。'),
 ('LINEやUTAGEの構築だけをお願いできますか。', 'はい、別途お見積りでお受けします。ご相談の際は、構築の前に、いまの個別相談の数と決まる件数を一緒に確認させてください。数を見てから作ったほうが、作り直しが少なくて済むためです。'),
 ('どのツールに対応していますか。', 'UTAGEとLINE公式アカウントを中心に扱っています。弊社自身も、お申し込みと日程調整をUTAGEで運用しています。いまお使いのツールがあれば、乗り換えではなく、まずそのまま生かせるかを見ます。'),
 ('説明会やセミナーがなく、LINEから個別相談に直接つないでいます。対象になりますか。', 'はい。説明会を挟むかどうかより、個別相談で決まる件数と、そこに来てくださる割合を先に見ます。'),
 ('講座やスクール以外でも、相談できますか。', 'はい。コンサルティングや士業など、個別相談・面談で販売する高単価の商品・サービスが中心です。'),
 ('広告をまだ出していません。それでも頼めますか。', 'はい。広告を使わずに始める「ご商談から」の範囲もあります。いまある個別相談や、貯まっているリストから始めます。'),
 ('成果報酬は、講座の売上全体にかかりますか。', 'かかりません。成果報酬の対象は、弊社が始めた広告など、弊社が担当した経路からのご成約だけです。「ご商談から」の範囲では、成果報酬はかかりません。'),
 ('費用はいくらですか。', '月額は伴走型が44,000円、伴走＋実務型が99,000円（いずれも税込）で、6ヶ月のご契約です。詳しくは<a href="price.html">料金と契約</a>をご覧ください。'),
]
course = f'''
{hero([('ホーム', 'index.html'), ('マーケティング支援', 'service.html'), ('講座・スクール・コンサルティングの方へ', None)], '講座・スクールの売上は、<br class="pc">説明会と個別相談のあとで決まる。',
      '講座・スクール・コンサルティングなど、個別相談で販売する高単価の商品の、<br class="pc">LINE登録からご成約までの導線を、個別相談の成約率から見直します。')}
<section class="sec bg-alt"><div class="wrap">
{dash('LINEを整えても、<br class="sp">個別相談で決まらない<br class="sp">講座の方へ')}
<div class="wrap--article prose" style="margin:0 auto;padding:0">
<p>株式会社エクスネットは、講座・スクール・コンサルティングなど、個別相談で販売する高単価の商品の売上を、広告より先に、面談で決まる件数から見直しています。</p>
<p>講座の販売では、広告やLP、LINEの構築とステップ配信に、多くの手間と費用がかけられています。しかし、登録が増えても、説明会に来てくださらない、個別相談で決まらない、決まらなかった方にその後なにもできていない、という状態では、手前にかけた費用が売上に変わりません。</p>
<p>代表の猪飼は、2012年から自社の講座をつくり、ウェブから個別相談につないで販売してきました。弊社は、自社の広告アカウントを2度停止された経験があります。広告が止まったときにも、すでにある個別相談と自社のリストは残りました。そのため弊社は、広告より先に、個別相談と、その手前の説明会から見ます。そのうえで、LINE登録などの受け皿、貯まったリストへの配信、広告の順に直していきます。</p>
<p>広告を止めても説明会と個別相談が回り、決まらなかった方とも関係が続く形を、一緒につくります。</p>
</div>
<div class="mt-40" style="max-width:var(--container-article);margin-inline:auto">{more('代表メッセージを読む', 'message.html')}</div>
</div></section>

<section class="sec" id="flow"><div class="wrap">
{rule('講座の販売導線で、弊社が最初に見るところ')}
<p class="lead-c">弊社へご相談に来られた会社（講座・スクール以外の業種も含みます）のうち、自社で面談が何件あり、そのうち何件決まっているか。このどちらかを、弊社との商談の中で数字で答えられたのは3社に1社でした。手前の段の数字は細かく見られていても、後ろの段ほど数えられていないことがあります。</p>
<div class="tbl-wrap mt-40"><table class="tbl tbl--wide">
<thead><tr><th>段階</th><th>よく見られている数字</th><th>弊社が最初に見ること</th></tr></thead><tbody>
{''.join(f'<tr><th>{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in course_flow)}
</tbody></table></div>
</div></section>

<section class="sec bg-alt" id="numbers"><div class="wrap">
{rule('数字で見る、これまでの取り組み')}
<div class="tbl-wrap"><table class="tbl tbl--wide">
<thead><tr><th>取り組み</th><th>見た数字</th><th>結果</th></tr></thead><tbody>
<tr><th rowspan="2"><a href="case-edu.html">高単価の教育サービス</a><br>（お客様の事例、6ヶ月。弊社の役割はFacebook広告の運用と支援全体）</th><td>予約した面談に、来てくださった割合</td><td class="num">31.3% → 63.2%</td></tr>
<tr><td>LINE登録からの6ヶ月の合計</td><td>LINE登録954件、ご成約17件、売上1,206万円</td></tr>
<tr><th><a href="case-exnet-btob.html">弊社自身の高単価サービス</a><br>（2025年度、1商材）</th><td>面談からご成約まで</td><td>面談95件、ご成約13件、売上1,602万円</td></tr>
</tbody></table></div>
<p class="note mt-24">同じ数字がほかの業種や商品で出るとは限りません。数え方は各ページに書いています。</p>
</div></section>

<section class="sec" id="points"><div class="wrap">
{rule('依頼先を選ぶときの5つの確認点に、<br class="sp">弊社の場合でお答えします')}
<p class="lead-c">講座の販売を外部に頼む前に、確かめておきたい5つの点です。</p>
<div class="steps mt-40">{''.join(f'<div class="step">{numh(f"{i:02d}", s, t)}<p>{d}</p></div>' for i, (t, s, d) in enumerate(course_points, 1))}</div>
</div></section>

<section class="sec bg-alt" id="ways"><div class="wrap">
{rule('入り方は2つあります')}
<p class="lead-c">違いは、日々の実務を誰が担うかです。どちらでも、設計と数字の判断は弊社が担います。</p>
<div class="two mt-40">
<a href="service.html#ways"><h3>伴走型</h3><p>配信や運用は御社のご担当者様が行い、弊社は設計、数字の判断、原稿の用意と添削を担います。やり方を社内に残したい講座・スクール向けです。</p>{more('サービスの詳細', 'service.html').replace('<a class="ex-more" href="service.html">', '<span class="ex-more">').replace('</a>', '</span>')}</a>
<a href="price.html"><h3>伴走＋実務型</h3><p>配信の修正、シナリオの差し替え、広告の運用まで、弊社の実務担当者が行います。社内に手を動かせる人がいない講座・スクール向けです。</p>{more('マーケティング支援の料金と契約', 'price.html').replace('<a class="ex-more" href="price.html">', '<span class="ex-more">').replace('</a>', '</span>')}</a>
</div></div></section>

<section class="sec" id="faq"><div class="wrap wrap--article">
{rule('よくある質問')}
{faq(course_faq)}
</div></section>

<section class="sec bg-alt"><div class="wrap">
{dash('まずは、いまの個別相談を<br class="sp">拝見させてください')}
<div class="two">
<a href="download.html"><h3>資料請求</h3><p>サービスの内容と料金をまとめた資料をお送りします。</p>{more('資料を受け取る', 'download.html').replace('<a class="ex-more" href="download.html">', '<span class="ex-more">').replace('</a>', '</span>')}</a>
<a href="contact.html"><h3>無料相談</h3><p>いまの個別相談と導線を拝見し、どこから手を付けるとよいかをお伝えします（オンライン45分）。</p>{more('相談を申し込む', 'contact.html').replace('<a class="ex-more" href="contact.html">', '<span class="ex-more">').replace('</a>', '</span>')}</a>
</div></div></section>

<section class="sec"><div class="wrap wrap--article">
{rule('関連するコラム')}
{rel_cols(['column-closing-rate.html', 'column-line-consult.html', 'column-no-show.html', 'column-lost-deals.html', 'column-consultant-marketing.html'], False)}
</div></section>
<aside class="side-toc" aria-label="このページの目次"><ol>
<li><a href="#flow">最初に見るところ</a></li><li><a href="#numbers">数字</a></li><li><a href="#points">5つの確認点</a></li>
<li><a href="#ways">2つの入り方</a></li><li><a href="#faq">よくある質問</a></li></ol>
<a class="ex-btn ex-btn--primary" href="contact.html">無料相談<span class="ex-arrow">→</span></a></aside>
{TOC_JS}
'''
doc('course.html', '講座・スクール・コンサルティングの方へ', course, 'service')

# ====================================================================
# AIの導入支援（exnet.biz/ai/）。名刺のQR・ビジネスモール（#shiwake）から来る人と、サイトのメニューから来る人向け（12-29 代表：共通のメニューに出す）
# 主役は「AIを入れたいけれど、何から任せるか決まらない社長」。12-17 木坂視点で一本道に組み直した：
# 並びは「3つの確認」の順。冒頭の動画（経理／面談の記録の切り替え）→ 現状 → なりたい姿 → 最初に任せる仕事の例2つ
# → 進め方 → 自社で回している → お問い合わせ → よくある質問 → 開発会社の方へ（最下段）。
# 動画は冒頭の1枠だけ（12-17 代表「見て分かる動画を置く」）。最初に出すのは経理（ビジネスモールの #shiwake から来る人が多い前提）。
# 「1人目」「係」は AI社員の前提がないと通じないので、見出し・本文では「最初に任せる仕事」と言う。
# 料金は載せない（話の中で伝える）。「AI社員」を見出し・商品名にしない。会社の名乗り（AIO用）は変えない
# ====================================================================
AI_H1_OPTIONS = [   # 見出しの候補（12-17）。代表が選び直すときは AI_H1 の番号を変える
    'AIに任せる最初の1つを、<br>一緒に決めてつくります',
    'AIを入れたいけれど、何から？<br>経理か面談の記録から、<br class="pc">最初の1つを動かします',
    '試算表は翌月の半ば、<br>約束は社長の頭の中。<br>そこからAIに任せます',
]
AI_H1 = AI_H1_OPTIONS[0]   # A（12-17 代表が決定。「冒頭は文字が多い」で2行に短くした）。料金は載せない（12-17 代表）
def ai_mail(subject, extra):
    return ('mailto:info@exnet.biz?subject=' + urllib.parse.quote(subject) + '&body=' +
            urllib.parse.quote('会社名：\nお名前：\n' + extra + '\n\nご相談の内容：\n'))
AI_MAIL = ai_mail('【AIの導入】ご相談', 'ご紹介者・お会いした場（あれば）：')
# 申し込みは UTAGE の「AI経営改善の無料相談（オンライン45分）」ページ（日時を選んで、お名前・メール・会社名を入れるだけ）。
# 12-17 代表「メール相談はハードルが高い。簡易的なフォームに」。メールは下に小さく残す。仕組みは design/utage/booking-tanaoroshi/README.md
AI_BOOK = 'https://ut.exnet.biz/p/tanaoroshi?utm_source=exnet_ai&utm_medium=referral'
# フォームDM（経理のAI簡易診断のご案内）の署名 https://exnet.biz/ai/keiri（/ai/?from=dm-ai へ転送）から来た方だけ、お願いをDMと同じ「簡易診断」にそろえる。
# ほかの方（名刺・紹介・検索）はAI経営改善の無料相談（45分）
AI_SHINDAN = 'https://ut.exnet.biz/p/uTSHQGSeNGNA'
AI_DM_SIGN = '/ai/?from=dm-ai'
# サイトの中から診断へ進む入口（2027-01-01 代表「進めてください」）。印を場所ごとに分けて、DM（dm-）と別に数える。/ai/＝web-ai、資料請求のページ＝web-dl
AI_SHINDAN_WEB = AI_SHINDAN + '?from=web-'
# 診断の結果（PDFのフッター）から /ai/?from=shindan で来た方には、ボタンを経理の無料相談に替える（12-27 代表「替えてください」）
# 経理専用の無料相談のページ（/ai/ の「AI経営改善の無料相談」45分とは別。こちらは30分）。変えたら src/qr-keiri-soudan.svg も作り直す
SD_BOOK_URL = 'https://exnet.biz/ai/free-consultation'   # 読めるURL。下の SD_BOOK_TO（UTAGEの申し込みページ）へ転送する
SD_BOOK_TO = 'https://ut.exnet.biz/p/w2SdkvTYRe3M'
AI_MAIL_DEV = ai_mail('【開発会社】紹介し合うご相談', 'お会いした場（交流会の名前など）：')
DESC['ai/index.html'] = DESC['ai/'] = ('AIを入れたいけれど、何から任せるか決まらない中小企業と一緒に、AIに最初に任せる仕事を決めてつくる、'
                                       '株式会社エクスネットのAIの導入支援です。たとえば経理の仕訳と試算表の下書きや、面談・打ち合わせの記録から始めます。開発会社の方からのご紹介も受けています。')
TITLES['ai/index.html'] = 'AIの導入支援｜中小企業がAIに最初に任せる仕事を、一緒に決めてつくる'
# 冒頭の動画（切り替え）。key, ボタンの文字, 動画, 静止画, 下の説明, GA4 のイベント名（12-16までと同じ名前で数える）
AI_VIDEOS = [
 ('shiwake', '経理', 'ai/shiwake-demo.mp4', 'ai/shiwake-demo-poster.webp',
  '経理の動き（60秒）。架空の数字で再現した画面です。', 'ai_shiwake_video_play'),
 ('kiroku', '面談の記録', 'ai/karte-demo.mp4', 'ai/karte-demo-poster.webp',
  '面談の記録の動き（68秒）。架空の会社で再現した画面です。', 'ai_video_play'),
]
ai_switch = ''.join(
    f'<button type="button" class="ex-btn ex-btn--panel {"ex-btn--primary" if i == 0 else "ex-btn--secondary"}" data-ai-show="{k}" aria-pressed="{"true" if i == 0 else "false"}">{lbl}</button>'
    for i, (k, lbl, *_r) in enumerate(AI_VIDEOS))
_v0 = AI_VIDEOS[0]
ai_examples = [   # 最初に任せる仕事の例。id は外からのリンク先（ビジネスモールは #shiwake）
 ('shiwake', '経理', '月次の数字を月初にそろえる',
  '経理のAI導入支援<span style="white-space:nowrap">「シワケさん」</span>です。領収書と通帳のデータから、仕訳と試算表の下書きまでをAIで素早く用意します。',
  '仕訳の案、試算表の下書き', '確認と判断。税務の判断と申告は、顧問税理士の方が行います'),
 ('kiroku', '面談の記録', '約束と期日を朝に知らせる',
  '面談や打ち合わせの記録を読み、約束と期日を覚えて、朝に知らせます。',
  '約束と期日のお知らせ、見積書などの下書き', '送るかどうかを決め、お客様に会う'),
]
ai_steps = [
 ('01', '無料相談<span data-ai-min>（45分）</span>', '何をAIに任せるか', '御社の1週間の仕事を一緒に書き出し、AIに任せられるものを3つまで挙げます。そのうえで、最初に任せる仕事を1つに決めます。'),
 ('02', '最初の1つをつくる', 'AIが毎日こなせる形に', '決めた仕事を、AIが毎日こなせる形につくります。AIが作るのは下書きまでで、送るかどうか、決めるかどうかは人が行います。'),
 ('03', '30日、一緒に直す', '使われ続けるところまで', '動き始めてから30日は、実際の使われ方を見ながら一緒に直します。30日後にお打ち合わせ（30分）をして、空いた時間の使い道と、次に任せる仕事を決めます。'),
]
# 交流会で実際に聞かれた質問から足したFAQ（12/8 の交流会で「どうやって提供されるのか」と聞かれた。LLMS_FAQ にも載せる）
FAQ_AI_FLOW = ('AIの導入は、どんな形で進みますか。', '最初に無料相談<span data-ai-min>（45分）</span>で、御社の1週間の仕事を一緒に書き出して、AIに最初に任せる仕事を1つに決めます。つくったあとの30日は、使われ方を見ながら一緒に直します。次に何を任せるかは、最初の1つが残した記録を見て一緒に考えます。')
# 面談で実際に聞かれた質問から足したFAQ（12/26 の面談で「試算表は本当にすぐ出るのか」と聞かれた。LLMS_FAQ にも載せる）
FAQ_KEIRI_WHEN = ('経理をAIに任せると、月次の試算表はいつ見られますか。', '月初にそろう形でつくります。弊社でも、以前は税理士事務所にお願いしていた試算表を、いまはAIが毎月作っています。代表が毎月の経理に使う時間は、まる1日から約10分の確認になりました（2026年12月時点、時間は代表の申告）。')
ai_faq = [
 FAQ_AI_FLOW,
 FAQ_KEIRI_WHEN,
 ('AIに詳しい社員がいなくても、頼めますか。', 'はい。何を任せるかを決めるところから、弊社が一緒に行います。'),
 ('費用はいくらですか。', '御社の業務と、任せる仕事の数によって変わるため、お話を伺ったうえでお伝えします。'),
 ('システムの開発やつなぎ込みも、お願いできますか。', 'ご相談いただけます。いまお使いのシステムとのつなぎ込みなど、開発が必要なところは、内容を伺ったうえで、弊社で行うか、開発会社の方にお願いするかをご相談します。'),
]
ai = f'''
<section class="fv ai-top">{crumb([('ホーム', 'index.html'), ('AI経営改善', 'ai-keiei.html'), ('AIの導入支援', None)]).replace('class="ex-crumb"', 'class="ex-crumb ai-top__crumb"')}
<div class="fv4 ai-top__fv wrap wrap--fv">
<div class="ai-top__media">
<div class="ai-switch"><p class="ai-switch__label">AIに任せると、ここまで用意されます</p><div class="ai-switch__btns" role="group" aria-label="動画の切り替え">{ai_switch}</div></div>
<div class="ai-video"><video autoplay muted loop playsinline controls preload="auto" poster="{_v0[3]}" width="1280" height="720" data-ai-video><source src="{_v0[2]}" type="video/mp4">お使いのブラウザでは動画を再生できません。</video></div>
<p class="ai-top__cap" data-ai-cap>{_v0[4]}</p></div>
<div class="fv4__card ai-top__card"><div class="ai-top__text">
<p class="fv4__name">株式会社エクスネット　AIの導入支援</p>
<h1 class="ai-top__title">{AI_H1}</h1>
<p class="fv4__lead">毎週くり返す仕事から1つを選び、使われるまでつくります。<br>空いた時間を、社長が本当に必要な仕事に使えるようにします。</p>
</div><div class="ai-top__act"><div class="fv4__cta"><a class="ex-btn ex-btn--primary ex-btn--section" href="{AI_BOOK}" data-ai-book>無料相談を申し込む（45分）<span class="ex-arrow">→</span></a></div>
</div></div>
</div>
</section>

<section class="sec"><div class="wrap">
{rule('こんなことはありませんか')}
<ul class="issues" style="border:1px solid var(--line)">
<li>試算表を見るのは、翌月の半ばになってから</li>
<li>前回の打ち合わせで何を約束したか、思い出すのに時間がかかる</li>
<li>AIのツールは契約したが、使っているのは社長だけ</li>
</ul>
<div class="wrap--article prose mt-40" style="margin-inline:auto;padding:0">
<p>AIで何でもできると言われても、何から任せるかが決まらないと、手が止まってしまいます。</p>
<p>毎朝、月次の数字やお客様との約束と期日をAIがそろえておけば、社長はそれを見て判断し、お客様と会う仕事に時間を使えます。</p>
</div></div></section>

<section class="sec bg-alt"><div class="wrap">
{rule('最初に任せる仕事の例')}
<p class="lead-c">何から任せるかは、御社の1週間の仕事を書き出してから決めます。<br class="pc">たとえば、次の2つです。</p>
<div class="two mt-40">{''.join(f"""<div class="ai-two" id="{k}"><p class="ai-two__label">{lbl}</p><h3>{t}</h3><p>{d}</p>
<dl class="ai-two__dl"><dt>AIがやること</dt><dd>{a}</dd><dt>人がやること</dt><dd>{h}</dd></dl>
<button type="button" class="ex-more ai-two__more" data-ai-show="{k}" data-ai-scroll>冒頭の動画で見る{circle()}</button></div>""" for k, lbl, t, d, a, h in ai_examples)}</div>
</div></section>

<section class="sec"><div class="wrap">
{rule('進め方')}
<div class="steps mt-40">{''.join(f'<div class="step">{numh(n, s, t)}<p>{d}</p></div>' for n, t, s, d in ai_steps)}</div>
<div class="mt-64" style="text-align:center"><p class="lead-c" style="text-align:center">AIの導入だけの場合との違いは、<br class="sp">こちらの表にまとめています。</p>
<div class="mt-24">{more('AI導入との違いを見る', 'ai-keiei.html#diff')}</div></div>
</div></section>

<section class="sec bg-alt"><div class="wrap">
{rule('エクスネットが行う理由')}
<div class="wrap--article prose" style="margin:0 auto;padding:0">
<p>弊社は、お客様にお渡しするやり方を、まず自社で毎月使って確かめています。</p>
<p>自社の経理には、以前は毎月まる1日かかっていました。いまはAIが仕訳と試算表の下書きまでを行い、人の作業は約10分の確認です（2026年12月時点、時間は自社の申告）。</p>
<p>ほかにも、月次の請求、面談の記録、広告の事前審査、Xとnoteへの発信、営業の文面の下書きなどを、AIとシステムで回しています。</p>
<p>エクスネットは2011年に創業し、いまはAI導入による経営の改善支援と、講座・スクール・コンサルティング事業のマーケティング支援を行っています。15年、面談で売る現場を見てきました。面談の記録をAIに任せるやり方は、その経験をもとにつくりました。</p>
</div>
<div class="mt-40" style="max-width:var(--container-article);margin-inline:auto">{more('代表メッセージを読む', 'message.html')}</div>
</div></section>

<section class="sec" id="contact"><div class="wrap">
{rule('お申し込み')}
<div class="ex-dlbar"><div><h3>AI経営改善の無料相談（オンライン45分）</h3><p>オンラインで、AIに任せる最初の1つを一緒に決めます。日時を選んで、お名前・メール・会社名を入れるだけです。</p></div>
<a class="ex-btn ex-btn--primary" href="{AI_BOOK}" data-ai-book>日時を選ぶ<span class="ex-arrow">→</span></a></div>
<p class="note mt-24" style="text-align:center" data-ai-min>ご相談はまだ早いという方は、<br class="sp"><a class="ex-ul" style="color:var(--link)" href="{AI_SHINDAN_WEB}ai">経理のAI簡易診断</a>（4問）をお使いください。<br>結果をPDFでお送りします。</p>
<p class="note mt-24" style="text-align:center">メール・お電話でのご相談は <a class="ex-ul" href="{AI_MAIL}" data-ai-mail>info@exnet.biz</a><span class="pc"> ／ </span><br class="sp"><span style="white-space:nowrap">03-6262-1694</span></p>
</div></section>

<section class="sec bg-alt" id="faq"><div class="wrap wrap--article">
{rule('よくある質問')}
{faq(ai_faq)}
{rel_cols(['column-shigyo-ai.html', 'column-keiri-ai.html', 'column-ai-tasks.html'])}
</div></section>

<section class="sec" id="dev"><div class="wrap">
{rule('開発会社の方へ')}
<p class="lead-c">お客様から「AIで何かできない？」と聞かれたら、<br class="pc">このページをそのままお客様に送ってください。</p>
<div class="two mt-40">
<div class="ai-two"><h3>御社にAIの相談が来たら</h3><p>何を任せるかが決まっていない段階のご相談を、弊社にご紹介ください。最初の1つを決めてつくり、開発が必要なところは御社にお戻しします。</p></div>
<div class="ai-two"><h3>弊社のお客様に開発が要るとき</h3><p>弊社のお客様で、システムの開発やつなぎ込みが必要になったときに、ご相談できる開発会社を探しています。</p></div>
</div>
<div class="mt-40" style="text-align:center">{more('紹介し合うご相談（メール）', AI_MAIL_DEV).replace('class="ex-more"', 'class="ex-more" data-ai-mail')}</div>
</div></section>

<section class="sec bg-alt"><div class="wrap">
{rule('エクスネットについて')}
<p class="lead-c">AI導入による経営の改善支援と、マーケティングの伴走支援を行う会社です。</p>
<div class="rows rows--grid">
<a class="ex-row" href="index.html"><span>トップページ<small>AI経営改善と、マーケティング支援のご案内</small></span>{circle()}</a><a class="ex-row" href="company.html"><span>会社情報<small>会社概要・沿革・代表</small></span>{circle()}</a>
<a class="ex-row" href="message.html"><span>代表メッセージ<small>代表取締役 猪飼 智弘</small></span>{circle()}</a><a class="ex-row" href="column.html"><span>コラム<small>面談と記録の話</small></span>{circle()}</a>
</div></div></section>
'''
# 動画の切り替え：ボタン（冒頭・例のカード）で冒頭の1枠の動画を差し替える。再生は動画ごとに今までと同じイベント名で数える
AI_DM_JS = ("<script>(function(){var f=new URLSearchParams(location.search).get('from')||'',S=f==='shindan';if(!S&&!/^dm-[a-z0-9]{1,8}$/.test(f))return;"
            "document.querySelectorAll('[data-ai-min]').forEach(function(n){n.remove()});document.querySelectorAll('[data-ai-book]').forEach(function(a){a.href=S?" + json.dumps(SD_BOOK_URL + '?utm_source=keiri_shindan_ai&utm_medium=referral') + ":" + json.dumps(AI_SHINDAN) + "+'?from='+f;a.removeAttribute('data-ai-book');var c=a.closest('#contact');"
            "var h=a.closest('.ex-header,.mmenu');a.firstChild.nodeValue=h?(S?'無料相談':'無料診断'):S?(c?'日時を選ぶ':'経理のAI化 無料相談を申し込む'):(c?'無料で診断する':'経理のAI簡易診断を受ける');"
            "a.addEventListener('click',function(){if(window.gtag)gtag('event',S?'keiri_soudan_click':'ai_shindan_click');});});"
            "var b=document.querySelector('#contact .ex-dlbar');b.querySelector('h3').textContent=S?'経理のAI化 無料相談（オンライン30分）':'経理のAI簡易診断（無料）';"
            "b.querySelector('p').textContent=S?'いまの経理の流れを伺いながら、AIに任せられる作業をお伝えします。デモンストレーションもご覧いただけます。日時を選んで、お名前・メール・会社名を入れるだけです。'"
            ":'選択式の4つの質問にお答えいただくと、AIに任せられる経理の作業と、短縮できる時間の目安をメールでお届けします。';})();</script>")
AI_JS = ("<script>(function(){document.querySelectorAll('[data-ai-mail]').forEach(function(a){a.addEventListener('click',function(){if(window.gtag)gtag('event','ai_contact_mail');});});"
         "document.querySelectorAll('[data-ai-book]').forEach(function(a){a.addEventListener('click',function(){if(window.gtag)gtag('event','ai_tanaoroshi_click');});});"
         # JS の中のパスは書き換えの対象外なので、/ai/ から見た形（ファイル名だけ）で渡す
         "var V=" + json.dumps({k: {'src': os.path.basename(s), 'poster': os.path.basename(p), 'cap': c, 'ev': e} for k, _l, s, p, c, e in AI_VIDEOS}, ensure_ascii=False) + ";"
         "var v=document.querySelector('[data-ai-video]'),cap=document.querySelector('[data-ai-cap]'),cur='" + _v0[0] + "',sent={};if(!v)return;"
         # スマホ（12-17 代表「ワンタップで横向きの全画面に」）：動画を1回タップすると、音ありの全画面にする。
         # Android の Chrome は横向きに固定する。iPhone は画面の回転に任せる（Safari は向きを固定できない）。閉じたら音なしの繰り返しに戻す
         "var sp=window.matchMedia('(max-width: 767px), (hover: none) and (pointer: coarse)').matches,H=sp?' 動画をタップすると、横向きの全画面・音ありで見られます。':'';"
         "function capOf(k){return V[k].cap+H;}"
         "if(sp){v.removeAttribute('controls');v.style.cursor='pointer';cap.textContent=capOf(cur);"
         "var fsEl=function(){return document.fullscreenElement||document.webkitFullscreenElement;};"
         "var back=function(){v.controls=false;v.muted=true;var p=v.play();if(p&&p.catch)p.catch(function(){});};"
         "v.addEventListener('click',function(){if(fsEl())return;v.muted=false;var p=v.play();if(p&&p.catch)p.catch(function(){});"
         "if(window.gtag)gtag('event','ai_video_fullscreen',{video:cur});"
         "if(v.requestFullscreen){v.requestFullscreen().then(function(){v.controls=true;if(screen.orientation&&screen.orientation.lock)screen.orientation.lock('landscape').catch(function(){});})"
         ".catch(function(){if(v.webkitEnterFullscreen)v.webkitEnterFullscreen();});}"
         "else if(v.webkitEnterFullscreen){v.webkitEnterFullscreen();}});"
         "document.addEventListener('fullscreenchange',function(){if(!fsEl()){try{screen.orientation.unlock();}catch(e){}back();}});"
         "v.addEventListener('webkitendfullscreen',back);}"
         "v.addEventListener('play',function(){var e=V[cur].ev;if(!sent[e]){sent[e]=1;if(window.gtag)gtag('event',e);}});"
         "function show(k){if(!V[k])return;"
         "document.querySelectorAll('.ai-switch [data-ai-show]').forEach(function(b){var on=b.getAttribute('data-ai-show')===k;b.setAttribute('aria-pressed',on?'true':'false');b.classList.toggle('ex-btn--primary',on);b.classList.toggle('ex-btn--secondary',!on);});"
         "if(k===cur)return;cur=k;v.poster=V[k].poster;v.querySelector('source').src=V[k].src;v.load();var p=v.play();if(p&&p.catch)p.catch(function(){});cap.textContent=capOf(k);}"
         "document.querySelectorAll('[data-ai-show]').forEach(function(b){b.addEventListener('click',function(){show(b.getAttribute('data-ai-show'));"
         "if(b.hasAttribute('data-ai-scroll'))document.querySelector('.ai-switch').scrollIntoView({behavior:'smooth',block:'start'});});});"
         "})();</script>")
doc('ai/index.html', 'AIの導入支援', ai, 'ai', extra_js=AI_DM_JS + AI_JS)
# ====================================================================
# AI経営改善（/ai-keiei.html）。サイトのメニュー・トップの「AI経営改善」から来る人向け（12-29 代表：/ai/ とは別に、なぜ行っているかと中身を語るページ）
# /ai/ は外部（名刺・ビジネスモール・フォームDM）から来る人向けに、URL も動画もそのまま残す。ページの名前は「AIの導入支援」
# 並び：なぜ行っているか（言葉は代表メッセージから）→ 弊社で起きたこと → AIの導入との違い → 進め方 → お引き受けしていないこと → 無料相談
# 料金は載せない。税務相談・返済の交渉の代理と読める書き方をしない。dx.html・message.html の文は変えない（審査中）
# ====================================================================
AI_KEIEI_BOOK = AI_BOOK.replace('utm_source=exnet_ai&', 'utm_source=exnet_aikeiei&')   # このページからの申し込みを、/ai/ と分けて数える
DESC['ai-keiei.html'] = ('株式会社エクスネットのAI経営改善は、日々の作業をAIに任せて経営者の時間をつくり、その時間を人と会うことや数字の判断に充てて、売上と利益の改善につなげるご支援です。'
                         '行っている理由、AI導入との違い、進め方をまとめました。')
TITLES['ai-keiei.html'] = 'AI経営改善｜経営者の時間を本来の仕事へ'
KEIEI_MAIL = ai_mail('【AI経営改善】ご相談', 'ご紹介者・お会いした場（あれば）：')
keiei_steps = [
 ('01', '無料相談（45分）', '何をAIに任せるかを決める', 'お客様の1週間の仕事を一緒に書き出し、AIに任せられるものを3つまで挙げて、最初に任せる1つを決めます。費用は任せる仕事によって変わるため、お話を伺ったうえでお伝えします。ご依頼いただくかどうかは、そのあとにお決めください。'),
 ('02', '最初の1つをつくる', 'AIに任せられる形にする', '決めた仕事の手順と決まりを伺い、AIが同じやり方でくり返せるようにつくります。あわせて、仕事の記録が文字で残る形にします。AIが用意するのは下書きまでで、確認と判断は人が行います。'),
 ('03', '30日、一緒に直す', '社内で使われるところまで', '動き始めてから30日は、実際の使われ方を見ながら調整します。あわせて、どのくらい時間が空いたかを確かめます。'),
 ('04', '30日後のお打ち合わせ（30分）', '空いた時間の使い道を決める', '取引先を訪ねる、数字を見て次の手を考えるなど、空いた時間を何に充てるかを一緒に考えます。次にAIに任せる仕事は、最初の1つが残した記録を見ながら選びます。続けるかどうかは、お客様に決めていただきます。'),
]
# 図解：仕事をAIに任せる → 時間が空く／記録が残る → できるようになること → つながる先。表の代わりなので、同じ内容の表は並べない
def _kf_way(name, text, out):
    return f'<li><div class="keiei-fig__card"><b>{name}</b><span>{text}</span></div><p class="keiei-fig__out"><small>つながる先</small>{out}</p></li>'
KEIEI_FIG = ('<figure class="fig keiei-fig mt-64" aria-label="仕事をAIに任せてから、売上と利益の改善につながるまで">'
  '<p class="keiei-fig__root">仕事をAIに任せる</p><div class="keiei-fig__groups">'
  '<div class="keiei-fig__g"><p class="keiei-fig__label">時間が空く</p><ul>'
  + _kf_way('人と会う時間', 'お客様や経営者の方と直接会い、ご相談やご紹介をいただく機会を増やせる', '売上')
  + '</ul></div><div class="keiei-fig__g keiei-fig__g--2"><p class="keiei-fig__label">記録が残る</p><ul>'
  + _kf_way('業務の改善案', '手間のかかる作業や、くり返している間違いを見つけて直せる', '利益')
  + _kf_way('経営判断の材料', '価格や力を入れる仕事を、数字とこれまでの経緯を見て決められる', '売上と利益')
  + '</ul></div></div></figure>')
keiei = f'''
<section class="ex-hero"><div class="wrap--header">{crumb([('ホーム', 'index.html'), ('AI経営改善', None)], True)}<div class="ex-hero__body"><h1>経営者の時間を<br>本来の仕事へ</h1>
<p>本来、経営者にしかできない仕事は、人と直接会って関係を築くことと、<br class="pc">数字を見て判断することだと考えています。<br>AI経営改善とは、日々の作業をAIに任せ、その仕事に使える時間をつくり、<br class="pc">会社の売上と利益の改善につなげる支援です。</p>
<div class="ex-hero__cta"><a class="ex-btn ex-btn--on-navy" href="#flow">進め方を見る<span class="ex-arrow">→</span></a><a class="ex-btn ex-btn--on-navy-fill" href="{AI_KEIEI_BOOK}" data-ai-book>無料相談<span class="ex-arrow">→</span></a></div></div></div></section>

<section class="sec bg-alt" id="why"><div class="wrap">
{rule('AI経営改善を行う理由')}
<div class="wrap--article prose mt-64" style="margin-inline:auto;padding:0">
<p>中小企業の経営者は、日々の作業に多くの時間をとられています。弊社代表の猪飼も、創業から長く同じ状況でした。人に会いに行けばよいと分かっていながら、動けずにいました。それが変わったのは、仕事をAIに任せるようになってからです。</p>
<p>やるべきことが分かっていても時間がとれない経営者の方に、人に会い、数字を見て判断する時間を取り戻していただくことが、弊社がAI経営改善を行う<span style="white-space:nowrap">理由です。</span></p>
<div class="mt-40">{more('代表メッセージを読む', 'message.html')}</div>
</div>
</div></section>

<section class="sec" id="own"><div class="wrap">
{rule('弊社で起きたこと')}
<div class="feat keiei-own mt-64"><div class="feat__media">{fig_change('<small>まる</small>1<small>日</small>', '<small>約</small>10<small>分</small>', '', '例：毎月の経理に、代表が使う時間', ('以前', 'いま'))}</div><div>
<h3>空いた時間で、経営者の方と<br>会う機会が増えました</h3>
<div class="prose"><p>毎月の経理は、AIに任せた仕事の一例です。代表が行うのは、経理関連サイトへのログインと試算表の確認だけです。ほかにも、次の仕事をAIとシステムに任せています。</p>
<ul><li>お客様への毎月の請求</li><li>打ち合わせの記録の整理と、約束や期日の<span style="white-space:nowrap">お知らせ</span></li><li>初めてお会いする方との面談前の下調べ</li><li>記事や連絡文の下書き</li></ul>
<p>日々の作業をAIに任せたことで、経営者の方との交流や、お客様との打ち合わせに使える時間が大きく増えました。2026年からは、代表が新たな経営者の方にも会いに出掛けています。以前は、やりたくてもできなかったことです。</p></div>
{more('経理をAIに任せた記録を読む', 'column-keiri-ai.html')}
<p class="note mt-24">時点：2026年12月（時間は代表の申告）</p></div></div>
</div></section>

<section class="sec bg-alt" id="reason"><div class="wrap">
{rule('売上と利益の改善につながる理由')}
<div class="wrap--article prose mt-64" style="margin-inline:auto;padding:0">
<p>仕事をAIに任せると、経営者の時間が空くとともに、仕事の記録が残ります。</p>
<p>数字や打ち合わせの内容、決めたこととその理由を文字で残しておくと、AIはそれを読み、会社の実情をふまえた業務の改善案を出せるようになります。経営判断の材料としても使えます。</p>
</div>
{KEIEI_FIG}
<div class="wrap--article prose keiei-ex mt-64" style="margin-inline:auto;padding:0">
<h3>記録を経営の判断に使った例</h3>
<p>弊社では、経理の数字、打ち合わせの内容、代表が判断した理由を残しています。AIがそれを読んで業務の改善案を出し、採用するかどうかは代表が決めています。</p>
<p>2026年9月に初めて面談した方を記録で数えると、その多くは、先にお会いした経営者の方からのご紹介やお誘いがきっかけでした。人に会いに行くことが次のご相談につながると確かめられたため、代表は引き続き、その時間を優先すると決めました。</p>
<p class="note">※売上や利益の金額をお約束するものではありません。</p>
</div>
</div></section>

<section class="sec" id="diff"><div class="wrap">
{rule('AI導入との違い')}
<p class="lead-c mt-64">AI経営改善には、AIの導入も含まれます。<br>そのうえで、空いた時間の使い道を決め、<br class="sp">残った記録を次の改善に使います。</p>
<div class="tbl-wrap mt-40"><table class="tbl tbl--cmp">
<thead><tr><th></th><th>AIの導入だけの場合</th><th>AI経営改善</th></tr></thead><tbody>
<tr><th>目的</th><td>作業を早く終わらせる</td><td>経営者の時間をつくり、<span class="pc-line">売上と利益の改善につなげる</span></td></tr>
<tr><th>最初に見るもの</th><td>AIに任せたい作業</td><td>1週間の仕事の全体</td></tr>
<tr><th>最後に決めること</th><td>AIの使い方と担当</td><td>空いた時間の使い道</td></tr>
</tbody></table></div>
</div></section>

<section class="sec bg-alt" id="flow"><div class="wrap">
{rule('進め方')}
<div class="steps keiei-steps mt-64">{''.join(f'<div class="step">{numh(n, s, t)}<p>{d}</p></div>' for n, s, t, d in keiei_steps)}</div>
<div class="mt-64" style="max-width:var(--container-article);margin-inline:auto">{more('任せる仕事の例を動画で見る', 'ai/')}</div>
</div></section>

<section class="sec" id="scope"><div class="wrap">
{rule('お引き受けしていないこと')}
<div class="tbl-wrap mt-64"><table class="tbl tbl--stack"><tbody>
<tr><th>税務の判断と申告</th><td>税理士の方が行います。弊社は、仕訳や試算表の下書きまでを用意します。</td></tr>
<tr><th>融資や返済の交渉</th><td>金融機関との交渉の代理は行っていません。</td></tr>
<tr><th>最終の確認と決定</th><td>お客様に行っていただきます。弊社が判断を代行することはありません。</td></tr>
</tbody></table></div>
</div></section>

<section class="sec bg-alt" id="contact"><div class="wrap">
{dash('まずは、1週間のお仕事を<br class="sp">伺わせてください')}
<div class="ex-dlbar"><div><h3>AI経営改善の無料相談（オンライン45分）</h3><p>AIに任せる最初の1つを、一緒に決めます。AIに詳しい方が社内にいなくても、ご相談いただけます。日時を選んで、お名前・メール・会社名をご入力ください。</p></div>
<a class="ex-btn ex-btn--primary" href="{AI_KEIEI_BOOK}" data-ai-book>日時を選ぶ<span class="ex-arrow">→</span></a></div>
<p class="note mt-24" style="text-align:center">メール・お電話でのご相談は <a class="ex-ul" href="{KEIEI_MAIL}" data-ai-mail>info@exnet.biz</a><span class="pc"> ／ </span><br class="sp"><span style="white-space:nowrap">03-6262-1694</span></p>
</div></section>
'''
KEIEI_JS = ("<script>(function(){[['[data-ai-mail]','ai_contact_mail'],['[data-ai-book]','ai_tanaoroshi_click']].forEach(function(x){document.querySelectorAll(x[0]).forEach(function(a){"
            "a.addEventListener('click',function(){if(window.gtag)gtag('event',x[1]);});});});})();</script>")
# 構造化データと llms.txt に載せる定義。ページの冒頭の文と同じであることを、つくるたびに確かめる
KEIEI_DEF = 'AI経営改善とは、日々の作業をAIに任せ、その仕事に使える時間をつくり、会社の売上と利益の改善につなげる支援です。'
assert KEIEI_DEF in strip_tags(keiei), 'AI経営改善の定義がページの文と違います（KEIEI_DEF を直す）'
KEIEI_DEF = KEIEI_DEF.replace('その仕事に使える時間', '経営者が本来の仕事に使える時間')   # 単独で読まれるため「その仕事」を言い換える
doc('ai-keiei.html', 'AI経営改善', keiei, 'ai', extra_js=KEIEI_JS)


# ── 経理のAI簡易診断の結果（フォームDMの申し込みページ → 自動メールのリンクで開く。noindex、メニューには出さない） ──
# 中身の出し分けは src/shindan.js。選択肢はUTAGEのフォームと同じ順番にする（design/utage/keiri-shindan/README.md）
SD_QS = [
 ('q1', '領収書や請求書は、どのように届きますか', ['ほとんど紙', 'メールやサイトからのデータが多い', '紙とデータが半々くらい']),
 ('q2', '仕訳の入力は、主にどなたがされていますか', ['代表（ご自身）', '社員・スタッフ', '税理士事務所などに依頼']),
 ('q3', '会計ソフトは、何をお使いですか', ['クラウド会計（freee・マネーフォワードなど）', 'パソコンに入れる会計ソフト（弥生会計など）', 'エクセルや手書き', '税理士事務所に任せている・わからない']),
 ('q4', '経理の作業に、月にどのくらいかかっていますか', ['3時間未満', '3〜10時間', '10〜20時間', '20時間以上', 'わからない']),
]
SD_PROMPT = '添付した領収書を表にしてください。列は、日付、支払先、金額、内容、勘定科目の案の5つです。読み取れないところは推測で埋めず、「要確認」と書いてください。'
# 仕訳を税理士事務所などに任せている方（2問目の3つ目）には、領収書の撮影をすすめない。撮る手間が増えるだけなので（12-28 代表の指摘）、届いた試算表をAIで読む手順を出す
# data-sd-for="self"／"tax" の出し分けは src/shindan.js
SD_PROMPT_TAX = '添付した2か月分の試算表を、期首からの累計ではなく、それぞれ1か月分の金額で比べてください。前月から大きく変わった科目を5つ選び、金額の差を表にしてください。1か月分の金額が読み取れないところは「要確認」と書いてください。変わった理由は推測で書かず、私が確認したほうがよいことを質問の形で挙げてください。'
SD_TAX_STEPS = ['税理士事務所から届いた試算表を、直近の2か月分用意します。PDFやエクセルはそのまま使い、紙の場合は損益計算書のページだけを撮影します。毎月届いていない場合は、直近の2か月分をいただけるか、税理士の先生にご確認ください。',
 'できた表の金額を、元の試算表と見比べます。',
 'AIが挙げた質問のうち、ご自身で分からないものは、税理士の先生に確認します。']
SD_TAX_NOTE = '取引先名や個人名が載っているページは、添付する前に外してください。入力した内容をAIの学習に使わせない設定になっているかも、先にご確認ください。'
def sd_row(name, ai_key, hu_key, ai_t='', hu_t=''):
    a = f' data-sd="{ai_key}"' if ai_key else ''
    h = f' data-sd="{hu_key}"' if hu_key else ''
    return f'<tr><th>{name}</th><td data-l="AIに任せられること"><span{a}>{ai_t}</span></td><td data-l="人に残すこと"><span{h}>{hu_t}</span></td></tr>'
# 結果の1枚目は「代表からの手紙」（文は12-27 代表が書いたもの）。4つの答えで変わる3段落だけ src/shindan.js が入れる。画面とPDFで同じ文を使う
def sd_letter(link):
    return f"""<p>経理のAI簡易診断をご利用いただき、ありがとうございます。<br>改めまして、株式会社エクスネット代表の猪飼と申します。</p>
<p data-sd="l-now"></p>
<p data-sd-for="tax">弊社も以前は税理士の先生と毎月の顧問契約を結んでおりましたが、今は書類集めから仕訳、試算表の下書きまでをAIに任せています。私の作業は月に10分ほどの確認だけで、税理士の先生への費用も決算時だけとなりました。</p>
<p data-sd-for="tax"><span data-sd="l-fee"></span></p>
<p><span data-sd="l-first"></span><span data-sd="l-how"></span></p>
<p><span data-sd="l-time"></span><span data-sd="l-basis"></span></p>
<p data-sd-for="self">弊社も以前は、書類を集めて仕訳を整理するだけで1日がかりでした。</p>
<p data-sd-for="self">今は書類集めから仕訳、試算表の下書きまでをAIに任せており、私の作業時間は、月に10分ほどの確認だけに短縮されました。決算と申告は、税理士の先生にお願いしています。</p>
<p>{'このあと' if link == 'web' else '次のページ'}に、<span class="sd-in" data-sd="l-try"></span>を載せました。お試しいただき、貴社に合った進め方を具体的に相談されたい場合は、30分の無料相談をご利用ください。</p>
<p>無料相談では、AIで経理がどう変わるかをデモンストレーションでご覧いただき、貴社に合わせた「経理の切り替え手順」をA4・1枚にまとめてお送りいたします。</p>"""
SD_SIGN = '株式会社エクスネット<br>代表 猪飼 智弘'
SD_AUTO = '前のページの作業と時間、上の表は、4つのご回答を弊社の基準に当てはめて自動で作成しています。書類の量や会社ごとの決まりによって、実際の時間は変わります。'
# PDF・印刷用の3枚（A4縦。表紙・手紙・手順）。色・文字・フッターは会社の資料のデザインシステム「EXNET 提案資料」の値。手紙として読めるよう、帯・色の面・囲みは使わない。
# 画面では隠し、印刷のときだけこちらを出す（site.css の末尾）
SD_BOOK = SD_BOOK_URL + '?utm_source=keiri_shindan_pdf&utm_medium=referral'
SD_QR = open(os.path.join(HERE, 'qr-keiri-soudan.svg')).read().strip()
def sdp_page(no, title, body):
    return (f'<div class="sdp sdp--{no}">' + (f'<p class="sdp-title">{title}</p>' if title else '') + f'<div class="sdp-body">{body}</div>'
            f'<div class="sdp-foot">{logo(f"lg-p{no}")}<a href="https://exnet.biz/ai/?from=shindan">https://exnet.biz/ai/</a><span>{no}</span></div></div>')
def sdp_row(name, ai, hu):
    f = lambda v: f'<span data-sd="{v}"></span>' if re.fullmatch(r'[a-z]-[a-z]{2}', v) else v
    return f'<tr><th>{name}</th><td>{f(ai)}</td><td>{f(hu)}</td></tr>'
SD_COVER = f'<div class="sdp sdp--cover"><div><p class="sdp-cover__t">経理のAI簡易診断<br>結果のご報告</p></div><p class="sdp-cover__by">株式会社エクスネット</p></div>'
SD_SHEETS = '<div class="sdp-all" aria-hidden="true">' + SD_COVER + sdp_page(1, '', f"""
{sd_letter('pdf')}
<p><a href="{SD_BOOK}">無料相談はこちら</a>（オンライン・30分）</p>
<p class="sdp-sign">{SD_SIGN}</p>""") + sdp_page(2, '<span data-sd="try-h"></span>', f"""
<div data-sd-for="self"><p>お使いのAI（Claude、ChatGPTなど）で、先月の領収書を使ってお試しいただけます。</p>
<ol class="sdp-steps">
<li>領収書を10枚選びます。紙のものはスマホで撮り、データで届いたものはPDFのまま使います。</li>
<li>AIに画像やPDFを添付し、次の文を送ります。<p class="sdp-prompt">{SD_PROMPT}</p></li>
<li>できた表の日付と金額を、元の領収書と見比べます。</li>
<li>勘定科目の案が普段と違うときは、「会食は、社外の方が一緒なら交際費」のように、貴社の決まりをAIに伝えます。その決まりを保存しておくと、翌月も同じ基準で頼めます。</li>
</ol>
<p>カード番号や個人の住所は、隠してから添付してください。入力した内容をAIの学習に使わせない設定になっているかも、先にご確認ください。</p></div>
<div data-sd-for="tax"><p>前月から大きく変わった科目と、確認したほうがよいことを整理する手順です。</p>
<ol class="sdp-steps">
<li>{SD_TAX_STEPS[0]}</li>
<li>お使いのAI（Claude、ChatGPTなど）に2か月分の試算表を添付し、次の文を送ります。<p class="sdp-prompt">{SD_PROMPT_TAX}</p></li>
<li>{SD_TAX_STEPS[1]}</li>
<li>{SD_TAX_STEPS[2]}</li>
</ol>
<p>{SD_TAX_NOTE}</p></div>
<p class="sdp-h">AIに任せられる作業と、人に残す作業</p>
<table class="sdp-tbl"><thead><tr><th>作業</th><th>AIに任せられること</th><th>人に残すこと</th></tr></thead><tbody>
{sdp_row('書類を集める', 'c-ai', 'c-hu')}{sdp_row('仕訳', 'e-ai', 'e-hu')}{sdp_row('試算表', 't-ai', '想定していた数字とずれていないかを確かめる')}{sdp_row('税務の判断・申告', 'AIには任せない', '税理士の先生に依頼する')}
</tbody></table>
<p class="sdp-small">{SD_AUTO}</p>
<div class="sdp-contact"><div><p class="sdp-h">経理のAI化 無料相談（オンライン30分）</p><p><a href="{SD_BOOK}">{SD_BOOK_URL}</a></p><p>info@exnet.biz　／　03-6262-1694</p></div><a class="sdp-qr" href="{SD_BOOK}">{SD_QR}</a></div>""") + '</div>'
DESC['ai/shindan.html'] = '経理のAI簡易診断の結果です。AIに任せられる経理の作業と、短縮できる時間の目安をお伝えします。'
SD_WEB_BOOK = SD_BOOK_URL + '?utm_source=keiri_shindan&utm_medium=referral'
shindan = f'''
<section class="sec bg-alt sd-head"><div class="wrap wrap--article">
<p class="sd-brand">株式会社エクスネット　AI経営改善</p>
<h1 class="sd-title">経理のAI簡易診断の結果</h1>
<details class="sd-edit" data-sd="edit"><summary>答えを選び直す</summary>
<form data-sd-form>{''.join(f'<label class="ex-field" for="sd-{k}">{q}<select id="sd-{k}" name="{k}" required><option value="">選んでください</option>' + ''.join(f'<option value="{i}">{o}</option>' for i, o in enumerate(opts, 1)) + '</select></label>' for k, q, opts in SD_QS)}
<button type="submit" class="ex-btn ex-btn--primary ex-btn--section mt-24">結果を見る<span class="ex-arrow">→</span></button></form></details>
</div></section>

<div data-sd="result" hidden>
<section class="sec sd-sec"><div class="wrap wrap--article sd-letter">
{sd_letter('web')}
<p><a class="ex-btn ex-btn--primary ex-btn--section" href="{SD_WEB_BOOK}" data-sd="book">無料相談はこちら<span class="ex-arrow">→</span></a></p>
<p class="sd-sign">{SD_SIGN}</p>
</div></section>

<section class="sec bg-alt sd-sec"><div class="wrap wrap--article">
<h2 class="sd-h" data-sd="try-h"></h2>
<div data-sd-for="self"><ol class="sd-steps">
<li>先月の領収書を10枚選びます。紙のものはスマホで撮り、データで届いたものはPDFのまま使います。</li>
<li>お使いのAI（Claude、ChatGPTなど）に画像やPDFを添付し、次の文を貼り付けて送ります。
<div class="sd-prompt"><p>{SD_PROMPT}</p><button type="button" class="sheet__tool" data-sd-copy>文をコピーする</button></div></li>
<li>できた表の日付と金額を、元の領収書と見比べます。</li>
<li>勘定科目の案が普段と違うときは、「会食は、社外の方が一緒なら交際費」のように、貴社の決まりをAIに伝えます。その決まりを保存しておくと、翌月も同じ基準で頼めます。</li>
</ol>
<p class="note sd-note">カード番号や個人の住所は、隠してから添付してください。入力した内容をAIの学習に使わせない設定になっているかも、先にご確認ください。</p></div>
<div data-sd-for="tax"><ol class="sd-steps">
<li>{SD_TAX_STEPS[0]}</li>
<li>お使いのAI（Claude、ChatGPTなど）に2か月分の試算表を添付し、次の文を貼り付けて送ります。
<div class="sd-prompt"><p>{SD_PROMPT_TAX}</p><button type="button" class="sheet__tool" data-sd-copy>文をコピーする</button></div></li>
<li>{SD_TAX_STEPS[1]}</li>
<li>{SD_TAX_STEPS[2]}</li>
</ol>
<p class="note sd-note">{SD_TAX_NOTE}</p></div>
</div></section>

<section class="sec sd-sec sd-end"><div class="wrap wrap--article">
<h2 class="sd-h">AIに任せられる作業と、人に残す作業</h2>
<table class="tbl sd-tbl"><thead><tr><th>作業</th><th>AIに任せられること</th><th>人に残すこと</th></tr></thead><tbody>
{sd_row('書類を集める', 'c-ai', 'c-hu')}
{sd_row('仕訳', 'e-ai', 'e-hu')}
{sd_row('試算表', 't-ai', '', hu_t='想定していた数字とずれていないかを確かめる')}
{sd_row('税務の判断・申告', '', '', 'AIには任せない', '税理士の先生に依頼する')}
</tbody></table>
<p class="note mt-24">このページの作業と時間は、4つのご回答を弊社の基準に当てはめて自動で作成しています。書類の量や会社ごとの決まりによって、実際の時間は変わります。</p>
<div class="sd-save"><button type="button" class="sheet__tool" data-sd="print">この結果をPDFで保存する・印刷する</button></div>
</div></section>
{SD_SHEETS}
</div>
'''
SD_JS = '<script>' + open(os.path.join(HERE, 'shindan.js')).read() + '</script>'
doc('ai/shindan.html', '経理のAI簡易診断の結果', shindan, simple=True, extra_js=SD_JS)

# ── 商談歩留まり試算ツール（11-11 公開。トップ・サービス・コラムから案内する） ──
# 計算はすべてブラウザの中だけ。数字は送信も保存もしない（GA4 にはイベント名だけ送る）
DESC['sheet.html'] = '面談の予約数、実施数、成約数と平均単価から、予約から成約までの各段階の歩留まりと、取りこぼした1件あたりの売上を試算します。登録は不要です。'
TITLES['sheet.html'] = '商談歩留まり試算ツール｜予約から成約までの取りこぼしを、金額で把握する'
SHEET_FIELDS = [  # id, ラベル, 数え方, 例（弊社2025年度・事例ページと同じ数字）, 必須
 ('s-book', '面談の予約数', '予約カレンダーに入った件数', '125', True),
 ('s-meet', '実際に面談した数', 'Zoomの履歴や、接客の記録', '95', True),
 ('s-won', 'ご成約数', '入金・ご契約の件数', '13', True),
 ('s-price', '平均単価（円・税込）', '売上 ÷ ご成約数でも構いません', '1232308', True),
 ('s-ad', '広告費（円）', '入れると、面談1件あたりの広告費が出ます', '1880000', False),
]
SHEET_QS = [
 ('q1', '予約の後、面談の前日か当日に、こちらから連絡していますか。'),
 ('q2', 'この1ヶ月で、決まらなかった面談の録画かメモを見返しましたか。'),
 ('q3', '決まらなかった方に、その後もう一度、個別に連絡していますか。'),
]
def sheet_field(i, label, hint, ex, req):
    em = ' <em>*</em>' if req else ' <small>（任意）</small>'
    return (f'<label class="ex-field" for="{i}">{label}{em}<input id="{i}" type="text" inputmode="numeric" autocomplete="off" data-ex="{ex}"{" required" if req else ""}>'
            f'<span class="sheet__hint">{hint}</span></label>')
def sheet_q(n, name, q):
    return (f'<fieldset class="sheet-q" data-q="{name}"><legend><span>問い{n}</span>{q}</legend>'
            f'<label><input type="radio" name="{name}" value="yes"> はい</label><label><input type="radio" name="{name}" value="no"> いいえ</label></fieldset>')

sheet = f'''
<section class="ex-phead sheet-hero"><div class="wrap--header">{crumb([('ホーム', 'index.html'), ('商談歩留まり試算ツール', None)])}</div>
<div class="ex-phead__body sheet-hero__body">
<p class="sheet-hero__eyebrow">予約から成約までの取りこぼしを、金額で把握する</p>
<h1 class="sheet-hero__name">商談歩留まり<wbr>試算ツール</h1>
<figure class="sheet-mock" role="img" aria-label="試算画面のイメージ。予約125件、面談95件、成約13件の棒グラフと、取りこぼし30件・82件、面談の実施率76.0%、成約率13.7%、成約率が1ポイント上がると約117万円増えることを示す">
<div class="sheet-mock__top"><i></i><i></i><i></i><span>商談歩留まり試算ツール</span><em>サンプル</em></div>
<div class="sheet-mock__body">
<div class="sheet-mock__chart"><p class="sheet-mock__h">段階別の件数</p>
<svg viewBox="0 0 420 250" aria-hidden="true">
<g class="sm-grid"><line x1="30" y1="20" x2="410" y2="20"/><line x1="30" y1="67" x2="410" y2="67"/><line x1="30" y1="114" x2="410" y2="114"/><line x1="30" y1="161" x2="410" y2="161"/></g>
<rect x="185" y="20" width="80" height="46" class="sm-ghost"/><rect x="310" y="20" width="80" height="160" class="sm-ghost"/>
<text x="225" y="49" class="sm-gv">−30</text><text x="350" y="96" class="sm-gv">−82</text><text x="350" y="118" class="sm-gl">取りこぼし</text>
<rect x="60" y="20" width="80" height="190" class="sm-bar"/><rect x="185" y="66" width="80" height="144" class="sm-bar"/><rect x="310" y="180" width="80" height="30" class="sm-bar"/>
<text x="100" y="46" class="sm-v">125</text><text x="225" y="92" class="sm-v">95</text><text x="350" y="202" class="sm-v">13</text>
<line x1="30" y1="210" x2="410" y2="210" class="sm-base"/>
<text x="100" y="236" class="sm-lb">予約</text><text x="225" y="236" class="sm-lb">面談</text><text x="350" y="236" class="sm-lb">成約</text>
</svg></div>
<ul class="sheet-mock__kpis">
<li><span>面談の実施率</span><b>76.0<small>%</small></b></li>
<li><span>面談の成約率</span><b>13.7<small>%</small></b></li>
<li><span>成約率+1ptで</span><b><small>+約</small>117<small>万円</small></b></li>
</ul></div></figure>
<p class="sheet-hero__lead">面談の予約数、実施数、成約数と平均単価から、各段階の歩留まりと、取りこぼした1件あたりの売上を試算します。登録は不要。入力した数値は、送信も保存もされません。</p>
<div class="ex-phead__cta"><a class="ex-btn ex-btn--primary" href="#input">試算する<span class="ex-arrow">→</span></a></div>
</div></section>

<section class="sec" id="input"><div class="wrap wrap--article">
<form class="sheet" data-sheet novalidate>
<div class="sheet__head"><h2 class="sheet__h">1. 数字を入れる</h2>
<div class="sheet__tools"><button type="button" class="sheet__tool" data-sheet-ex>例を入れてみる</button><button type="button" class="sheet__tool" data-sheet-none>まだ数えていない</button></div></div>
<p class="sheet__p">直近1ヶ月の数字を入れてください。分かれば、直近3ヶ月の合計のほうが、ぶれが小さくなります。</p>
<p class="sheet__ex" data-sheet-exnote hidden>弊社自身の2025年度（1商材）の数字を入れました。<a href="case-exnet-btob.html">事例ページ</a>と同じ数字です。</p>
<div class="sheet__grid">{''.join(sheet_field(*f) for f in SHEET_FIELDS)}</div>
<h2 class="sheet__h mt-40">2. 3つの問いに答える</h2>
{''.join(sheet_q(n, name, q) for n, (name, q) in enumerate(SHEET_QS, 1))}
<button type="submit" class="ex-btn ex-btn--primary sheet__go">計算する<span class="ex-arrow">→</span></button>
</form>

<div class="sheet-none box mt-40" data-sheet-nobox hidden>
<h2 class="sheet__h">来月1ヶ月、この3つだけ数えてみてください</h2>
<ol class="sheet-none__list">
<li><b>面談の予約数</b>：予約カレンダーに入った件数</li>
<li><b>実際に面談した数</b>：Zoomの履歴や、接客の記録</li>
<li><b>ご成約数</b>：入金・ご契約の件数</li></ol>
<p>数がそろったら、このページでもう一度入れてみてください。数字が手元になくても、無料相談の45分で一緒に数えることもできます。</p>
<div class="end-links mt-24">{more('無料相談の内容を見る', 'contact.html?from=sheet')}</div>
</div>
</div></section>

<section class="sec bg-alt" id="result" data-sheet-result data-clarity-mask="true" hidden><div class="wrap wrap--article">
<h2 class="sheet__h">結果</h2>
<div class="sheet-loss mt-24">
<div class="sheet-loss__box"><p class="sheet-loss__label">面談に至らなかった予約</p><p class="sheet-loss__num"><b data-r="noshow"></b>件</p><p class="sheet-loss__w">1件あたり <b data-r="perMeet"></b> の売上機会</p></div>
<div class="sheet-loss__box"><p class="sheet-loss__label">成約に至らなかった面談</p><p class="sheet-loss__num"><b data-r="lost"></b>件</p><p class="sheet-loss__w">成約率が1ポイント上がると <b data-r="up"></b></p></div>
</div>
<div class="tbl-wrap mt-40"><table class="tbl sheet-tbl"><tbody>
<tr><th>面談の実施率</th><td data-r="showRate"></td><td class="sheet-tbl__f">面談数 ÷ 予約数</td></tr>
<tr><th>面談の成約率</th><td data-r="winRate"></td><td class="sheet-tbl__f">ご成約数 ÷ 面談数</td></tr>
<tr><th>売上</th><td data-r="sales"></td><td class="sheet-tbl__f">ご成約数 × 平均単価</td></tr>
<tr><th>面談1件が生む売上</th><td data-r="perMeet"></td><td class="sheet-tbl__f">売上 ÷ 面談数</td></tr>
<tr><th>成約率が1ポイント上がると</th><td data-r="up"></td><td class="sheet-tbl__f">面談数 × 1% × 平均単価</td></tr>
<tr data-r-row="ad"><th>面談1件あたりの広告費</th><td data-r="adPer"></td><td class="sheet-tbl__f">広告費 ÷ 面談数</td></tr>
</tbody></table></div>
<div class="sheet-first mt-40"><p class="sheet-first__label">最初に試す1つ</p><p class="sheet-first__text" data-r="first"></p><div data-r="firstLink"></div></div>
<div class="sheet-copy mt-24"><button type="button" class="ex-btn ex-btn--secondary" data-sheet-copy>結果をコピー</button><span class="sheet-copy__done" data-sheet-copied role="status"></span></div>
<p class="sheet__p">コピーした文章は、社内の方や、ご紹介くださった方にそのまま渡せます。</p>
<div class="sheet-exit mt-40">
<p>数字は出たけれど、次に何を試すか迷ったら、45分で一緒に見ます。この結果をお持ちください。</p>
<div class="sheet-exit__btns"><a class="ex-btn ex-btn--primary" href="contact.html?from=sheet" data-sheet-to-contact>この結果で相談する<span class="ex-arrow">→</span></a><a class="ex-btn ex-btn--secondary" href="download.html">資料を受け取る<span class="ex-arrow">→</span></a></div>
</div>
<p class="note mt-24">表示する数字は入力した値からの計算で、成果をお約束するものではありません。</p>
</div></section>

<section class="sec"><div class="wrap wrap--article">
{rule('数字の読み方の例')}
<div class="prose mt-40"><p>お客様の事例では、予約した面談に来てくださる割合が、31.3%から63.2%になりました。予約の数が同じでも、実際にお話しできる方がおよそ2倍になる変化です。</p></div>
<div class="mt-24">{more('事例を読む', 'case-edu.html')}</div>
</div></section>

<section class="sec bg-alt"><div class="wrap">
{rule('代表から一言')}
<div class="rep" style="margin-top:var(--space-40)">
{photo(False)}
<div><div class="rep__roman">TOMOHIRO IKAI</div><p class="rep__name">猪飼 智弘</p><div class="rep__title">株式会社エクスネット 代表取締役</div>
<p class="rep__word">このツールが出すのは、入れていただいた数字からの計算だけです。一般的な答えであれば、ChatGPTなどのAIでも得られます。しかし、その数字の裏で御社の面談に何が起きているかは、実際の面談を拝見しないと分かりません。出てきた数字をお持ちいただければ、そこから一緒に確認いたします。</p>
{more('代表メッセージを読む', 'message.html')}</div></div>
</div></section>

<section class="sec"><div class="wrap wrap--article">
{rule('関連するコラム')}
{rel_cols(['column-no-show.html', 'column-closing-rate.html', 'column-lost-deals.html'], False)}
</div></section>
'''
SHEET_JS = '''<script>
(function(){var f=document.querySelector('[data-sheet]');if(!f)return;
function $(s){return document.querySelector(s)}function all(s){return document.querySelectorAll(s)}
function ev(n){try{if(window.gtag)gtag('event',n)}catch(e){}}
function num(id){var v=$('#'+id).value.replace(/[,，円\\s]/g,'').replace(/[０-９]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-65248)});return v===''?null:Number(v)}
function yen(v){if(v>=10000){var m=v/10000;return '約'+(m>=100?Math.round(m).toLocaleString('ja-JP'):(Math.round(m*10)/10).toLocaleString('ja-JP'))+'万円'}return Math.round(v).toLocaleString('ja-JP')+'円'}
function pct(v){return (Math.round(v*1000)/10).toFixed(1)+'%'}
var FIRST={q1:['次の予約から、前日に一言だけ個別に連絡してみてください。面談で何が分かるかも一行添えます。','column-no-show.html','予約した方が来てくださらない理由を読む'],
q2:['直近で決まらなかった3件を見返し、断られた理由を1行ずつ書いてみてください。','column-closing-rate.html','面談で決まる割合の見方を読む'],
q3:['先月決まらなかった方に、1通だけ個別に連絡してみてください。売り込みではなく、その後を伺う一通です。','column-lost-deals.html','決まらなかった方との、その後を読む'],
all:['手は打てています。次は、決まった方と決まらなかった方の違いを見る段階です。','contact.html?from=sheet','無料相談で一緒に見る']};
var last='';
function err(el,msg){var s=document.createElement('span');s.className='field-err';s.textContent=msg;el.appendChild(s)}
$('[data-sheet-ex]').addEventListener('click',function(){all('[data-ex]').forEach(function(i){i.value=Number(i.getAttribute('data-ex')).toLocaleString('ja-JP')});$('[data-sheet-exnote]').hidden=false;$('[data-sheet-nobox]').hidden=true;});
$('[data-sheet-none]').addEventListener('click',function(){var b=$('[data-sheet-nobox]');b.hidden=false;b.scrollIntoView({behavior:'smooth',block:'start'});ev('sheet_not_counted');});
f.addEventListener('submit',function(e){e.preventDefault();f.querySelectorAll('.field-err').forEach(function(x){x.remove()});
var ok=true,b=num('s-book'),m=num('s-meet'),w=num('s-won'),p=num('s-price'),ad=num('s-ad');
[['s-book',b],['s-meet',m],['s-won',w],['s-price',p]].forEach(function(a){if(a[1]===null||isNaN(a[1])||a[1]<0){ok=false;err($('#'+a[0]).closest('label'),'数字を入れてください')}});
if(ad!==null&&(isNaN(ad)||ad<0)){ok=false;err($('#s-ad').closest('label'),'数字で入れるか、空のままにしてください')}
if(ok&&m>b){ok=false;err($('#s-meet').closest('label'),'予約数より多くなっています')}
if(ok&&w>m){ok=false;err($('#s-won').closest('label'),'面談した数より多くなっています')}
if(ok&&m===0){ok=false;err($('#s-meet').closest('label'),'1以上を入れてください')}
var ans={};all('.sheet-q').forEach(function(q){var c=q.querySelector('input:checked');if(!c){ok=false;err(q,'はい・いいえを選んでください')}else ans[q.getAttribute('data-q')]=c.value});
if(!ok){var x=f.querySelector('.field-err');if(x)x.parentNode.scrollIntoView({block:'center'});return}
var noshow=b-m,lost=m-w,sales=w*p,per=sales/m;
var cand=[];if(ans.q1==='no')cand.push(['q1',noshow,0]);if(ans.q2==='no')cand.push(['q2',lost,1]);if(ans.q3==='no')cand.push(['q3',lost,2]);
cand.sort(function(a,c){return c[1]-a[1]||a[2]-c[2]});var key=cand.length?cand[0][0]:'all',fs=FIRST[key];
var r={noshow:noshow.toLocaleString('ja-JP'),lost:lost.toLocaleString('ja-JP'),perMeet:yen(per),up:'+'+yen(m*0.01*p),showRate:b?pct(m/b):'—',winRate:pct(w/m),sales:yen(sales),adPer:ad?yen(ad/m):'',first:fs[0]};
Object.keys(r).forEach(function(k){all('[data-r="'+k+'"]').forEach(function(n){n.textContent=r[k]})});
$('[data-r-row="ad"]').hidden=!ad;
$('[data-r="firstLink"]').innerHTML='<a class="ex-more" href="'+fs[1]+'">'+fs[2]+'<span class="ex-circle" aria-hidden="true"></span></a>';
last=['商談歩留まり試算ツールの結果','入れた数字：予約 '+b+'件／面談 '+m+'件／ご成約 '+w+'件／平均単価 '+Math.round(p).toLocaleString('ja-JP')+'円'+(ad?'／広告費 '+Math.round(ad).toLocaleString('ja-JP')+'円':''),
'・面談の実施率：'+r.showRate,'・面談の成約率：'+r.winRate,'・売上：'+r.sales,'・面談1件が生む売上：'+r.perMeet,(ad?'・面談1件あたりの広告費：'+r.adPer:null),
'・面談に至らなかった予約：'+r.noshow+'件（1件あたりの売上機会 '+r.perMeet+'）','・成約に至らなかった面談：'+r.lost+'件（成約率が1ポイント上がると '+r.up+'）','最初に試す1つ：'+fs[0],'https://exnet.biz/sheet.html'].filter(Boolean).join('\\n');
var res=$('[data-sheet-result]');res.hidden=false;$('[data-sheet-copied]').textContent='';res.scrollIntoView({behavior:'smooth',block:'start'});ev('sheet_calc');});
$('[data-sheet-copy]').addEventListener('click',function(){var d=$('[data-sheet-copied]');function done(){d.textContent='コピーしました';ev('sheet_copy')}
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(last).then(done,fb)}else fb();
function fb(){var t=document.createElement('textarea');t.value=last;t.setAttribute('readonly','');t.style.position='fixed';t.style.opacity='0';document.body.appendChild(t);t.select();try{document.execCommand('copy');done()}catch(e){d.textContent='コピーできませんでした。お手数ですが選択してコピーしてください'}t.remove()}});
all('[data-sheet-to-contact]').forEach(function(a){a.addEventListener('click',function(){ev('sheet_to_contact')})});
})();
</script>'''
SHEET_JS = SHEET_JS.replace('<span class="ex-circle" aria-hidden="true"></span>', circle())
doc('sheet.html', '商談歩留まり試算ツール', sheet, extra_js=SHEET_JS)

# ====================================================================
# 料金と契約
# ====================================================================
FAQ_INHOUSE = ('いずれは自社で回したいと考えています。どのくらいで、自社に任せられるようになりますか。', '弊社のご支援は、御社の中で回せる状態にすることを目指しています。初回のご契約は6ヶ月です。伴走型では、原稿は最初の2ヶ月は弊社が用意し、3ヶ月目からは御社の原稿を添削します。満了の30日前までに、自社で進めるか継続するかをお選びいただけます。')
price_faq = [
 ('なぜ、月額と成果報酬の組み合わせなのですか。', '月額をいただくのは、受け皿づくりやハウスリストの育成のように、すぐには数字に表れない打ち手にも取り組むためです。成果報酬をいただくのは、御社の売上が伸びるほど、弊社の売上も増える形にするためです。'),
 ('伴走＋実務型の99,000円は、どういう内訳ですか。', '運用費44,000円と実務費55,000円です。運用費は、設計、数字の判断、改善のご提案、毎週の報告、代表による月末のレビュー（30分）の分で、伴走型の月額と同じです。実務費は、弊社の実務担当者が日々の運用を担う作業の分です。'),
 ('月額の中には、どこまでの作業が含まれていますか。', '伴走型では、設計、数字の判断、改善のご提案、毎週の報告、代表による月末のレビュー（30分）が含まれます。原稿は最初の2ヶ月は弊社が用意し、3ヶ月目からは御社の原稿を添削します。公式LINEで面談につなぐ仕組みも含みます。伴走＋実務型では、これに日々の運用が加わります。配信の修正、シナリオの差し替え、広告の運用と入稿です。「ご商談から」「集客から」のどちらの範囲でも、月額は変わりません。'),
 ('伴走型と伴走＋実務型で、作業の量に上限はありますか。', '伴走型では、実務を担当する方を社内で1名お決めいただきます（お一人で事業をされている場合は社長ご自身）。弊社へのご依頼の作業が月4時間を超える場合は、伴走＋実務型をご提案します。伴走＋実務型の実務は月約15時間までで、範囲と上限はご契約の前に書面で決めます。上限を超える作業が必要な場合は、着手の前にお見積りし、ご了承をいただいてから進めます。'),
 ('成果報酬の料率は、売上が大きくなるとどう変わりますか。', '増えた売上が大きいほど、率は下がります。その月の対象売上のうち、300万円までは20%、300万円を超え1,000万円までの部分は10%、それを超える部分は5%です。対象売上が500万円の月は、300万円×20%＋200万円×10%＝80万円になります。'),
 ('売上がどのくらい増えれば、費用を払っても御社はプラスになりますか。', '増えた売上のうち8割は御社に残ります。月額を含めて手元がプラスになるのは、増えた売上が、伴走型で月55,000円、伴走＋実務型で月123,750円を超えたときです（月額÷0.8。増えた売上が300万円までの範囲）。商品の原価と広告費は含めていません。集客から始める場合は、広告費を加えた額が目安です。ご商談からの範囲では成果報酬が生じないため、増えた売上が月額を超えた時点でプラスです。'),
 ('「増えた売上」は、どうやって確かめますか。', '弊社が担当した経路から来たお客様のご成約かどうかで判定します。どの経路が弊社の担当かはご契約の前に書面で決め、毎月の成約数は、毎週の報告で御社と同じ数字を見ながら確認します。'),
 ('成果報酬は、税込と税抜のどちらで計算しますか。', '各月の税込売上で判定します（累計ではありません）。税込売上をもとに計算するため、計算した額に消費税を加算することはありません。'),
 ('「ご商談から」の範囲でも、成果報酬はかかりますか。', 'かかりません。既存の経路から来た面談で決まる件数が増えても、増えた分はすべて御社に残ります。成果報酬の対象は、弊社が始めた広告など、弊社が担当した経路からのご成約だけです。フォームDM経由の売上も対象外です。'),
 ('成果報酬を支払えない業種（士業など）でも依頼できますか。', 'ご依頼いただけます。法令や業界の規程により成果報酬をお支払いいただけない業種の方には、成果報酬をいただかない形をご用意しています。内容と費用はご相談のうえで決めますので、無料相談でお聞かせください。'),
 ('広告費は誰が払いますか。弊社に預ける必要はありますか。', '広告費は御社から媒体へ直接お支払いいただき、広告アカウントも御社名義のまま運用します。弊社が広告費をお預かりしたり、立て替えたりすることはありません。'),
 ('広告代理店の「広告費の◯%」という手数料とは、何が違いますか。', '手数料の形では、広告費が増えるほど運用する側の売上が増えます。弊社は広告費の◯%をいただかないので、御社が広告費を増やしても弊社の取り分は増えません。決まる件数を増やすことが、弊社の売上につながります。'),
 ('契約期間はどのくらいですか。まず3ヶ月だけ試すことはできますか。', 'ご契約は6ヶ月からです。ご商談の改善は早ければ1ヶ月以内に効き始めますが、成約率の変化を数字で確かめられるまでに2〜3ヶ月かかります。ハウスリストの活用には、さらに時間がかかります。そのため3ヶ月目の月末に、残りの3ヶ月で何を続け、何を変えるかを一緒に決めます。6ヶ月の満了の前に、自社で進めるか、継続するかをお選びいただきます。'),
 FAQ_INHOUSE,
 ('伴走型から伴走＋実務型へ、途中で変えられますか。', '入り方の切り替えは、原則として6ヶ月の満了時に承ります。継続を選ばれるときに、入り方も選び直せます。'),
 ('LPやLINEの構築は月額に含まれますか。', '含まれません。LP制作やUTAGEの初期構築など、新たに作る作業は1件ごとにお見積りします。お見積りは制作費とディレクション費（完成イメージのすり合わせ・確認）を分けてお示しし、ご了承をいただいてから着手します。着手の前に、完成イメージに近い参考例を1つお送りください。修正は2回まで含み、3回目以降は改めてお見積りします。')]
price = f'''
{hero([('ホーム', 'index.html'), ('マーケティング支援', 'service.html'), ('マーケティング支援の料金と契約', None)], 'マーケティング支援の料金と契約',
      'いただくのは、月額と、弊社が担当した経路から生まれた売上に対する成果報酬です。設計費や着手金はいただきません。<br class="pc">LPやUTAGEなどを新しく構築する場合だけ、別途お見積りします。', False)}
<section class="sec bg-alt" id="monthly"><div class="wrap">
{rule('月額')}
<div class="tbl-wrap"><table class="tbl tbl--cmp">
<thead><tr><th></th><th>伴走型</th><th>伴走＋実務型</th></tr></thead><tbody>
<tr><th>月額（税込）</th><td class="num">44,000円</td><td class="num">99,000円</td></tr>
<tr><th>日々の実務をするのは</th><td>御社のご担当者様</td><td>弊社の実務担当者</td></tr>
<tr><th>弊社が行う作業の目安</th><td>月4時間まで</td><td>月約15時間まで</td></tr>
<tr><th>原稿</th><td>最初の2ヶ月は弊社が用意し、3ヶ月目からは御社の原稿を添削</td><td>弊社が作成</td></tr>
<tr><th>広告の運用</th><td>御社が運用し、弊社が設計と数字の判断</td><td>弊社が運用（別料金なし）</td></tr>
<tr><th>公式LINEで面談につなぐ仕組み</th><td>含みます</td><td>含みます</td></tr>
<tr><th>毎週の報告と月末のレビュー（30分）</th><td>含みます</td><td>含みます</td></tr>
</tbody></table></div>
<ul class="list-dash note">
<li>伴走型は、社内で実務を担当する方を1名お決めいただきます。</li>
<li>広告費は、御社から媒体へ直接お支払いいただきます。</li>
<li>LP・UTAGE・LINEを新しく構築する作業は、月額に含まれません。必要な場合は、別途お見積りします。</li>
</ul></div></section>

<section class="sec" id="fee"><div class="wrap">
{rule('成果報酬は、増えた売上にだけ')}
<p class="lead-c">弊社が担当した経路から生まれたご成約の売上に対して、毎月末日で締めて計算します。<br class="pc">対象売上が大きくなるほど、率が下がります。</p>
<div class="tbl-wrap tbl-wrap--article mt-40"><table class="tbl tbl--half">
<thead><tr><th>その月の対象売上</th><th>率</th></tr></thead><tbody>
<tr><th>300万円まで</th><td class="num">20%</td></tr>
<tr><th>300万円を超え、1,000万円までの部分</th><td class="num">10%</td></tr>
<tr><th>1,000万円を超える部分</th><td class="num">5%</td></tr>
</tbody></table></div>
<div class="box box--article mt-24"><h3>計算の例</h3><p>その月の対象売上が500万円の場合：<span class="calc">300万円×20%＋200万円×10%＝80万円</span></p></div>
<ul class="list-dash box--article mt-24" style="margin-left:auto;margin-right:auto">
<li>ご商談からの範囲ではかかりません。御社がもともとお持ちの経路からの売上は、増えた分もすべて御社に残ります。</li>
<li>対象のご成約がなければ、お支払いは月額だけです。</li>
</ul>
</div></section>

<section class="sec bg-alt" id="term"><div class="wrap">
{rule('ご契約の条件')}
<div class="tbl-wrap"><table class="tbl tbl--stack"><tbody>
<tr><th>ご契約期間</th><td>初回の契約期間は6ヶ月となり、自動更新はありません。満了の30日前までに、自社で進める（ご契約の終了）か継続をお選びいただきます。6ヶ月以上ご一緒したお客様は、顧問への移行もご相談いただけます。継続の場合は1ヶ月ごとのご契約で、30日前にお申し出いただければ終了できます</td></tr>
<tr><th>ご契約時のお支払い</th><td>月額の3ヶ月分（伴走型 <span class="num">132,000円</span>／伴走＋実務型 <span class="num">297,000円</span>）</td></tr>
<tr><th>4ヶ月目以降</th><td>毎月10日に、月額をお支払いいただきます（継続の場合も同じです）</td></tr>
<tr><th>成果報酬</th><td>毎月末日で締め、翌月にご請求します</td></tr>
<tr><th>お支払い方法</th><td>クレジットカード（ご契約時のお支払いは、銀行振込もお選びいただけます）</td></tr>
<tr><th>途中のご解約・値引き</th><td>6ヶ月の間の途中解約と、値引きはお受けしていません</td></tr>
</tbody></table></div>
<p class="note mt-24">このページの料金は、新しくご契約いただく場合のものです。すでにご契約中のお客様は、ご契約書の条件のままです。</p>
</div></section>

<section class="sec" id="faq"><div class="wrap wrap--article">
{rule('料金・契約についてよくある質問')}
{faq(price_faq)}
</div></section>
<section class="sec"><div class="wrap wrap--article">
{rule('関連するコラム')}
{rel_cols(['column-ad-fee.html', 'column-outsourcing.html', 'column-cost-per-meeting.html'], False)}
</div></section>
'''
doc('price.html', 'マーケティング支援の料金と契約', price, 'service')

# ====================================================================
# 考え方
# ====================================================================
approach = f'''
{hero([('ホーム', 'index.html'), ('考え方', None)], '考え方',
      '商談から入る理由と、増えた売上からだけ成果報酬をいただく理由など、<br class="pc">ご契約の前に確かめていただきたい弊社の考え方をまとめました。')}
<section class="sec bg-alt"><div class="wrap"><div class="voice">
{dash('集客を<br>増やしても、<br>売上が安定しない', True)}
<div><p class="voice__q">「広告費も、外注先も変えてみた。それでも、勝ちパターンが見えない。」</p>
<div class="prose">
<p>面談で販売する高単価の商品・サービスでは、リードの数よりも、面談で決まるかどうかが売上を左右します。それでも多くの会社では、成果が出ないときに、まず広告に手を入れます。しかし、広告費を増やし、運用者を替えても、決まる件数が変わらないことは少なくありません。</p>
<p>新しいお客様に目が行くのは、自然なことです。弊社の代表も、長くそうでした。新規を追いかけているほうが、仕事をしている実感があるからです。</p>
<p>弊社は、広告に手を入れる前に、手を入れる順番から見直します。同じ広告費、同じ面談の数のままでも、決まる件数が変われば売上は変わります。</p>
</div></div></div></div></section>

<section class="sec"><div class="wrap">
{rule('高単価の商品・サービスで、<br class="sp">なぜ商談から入るのか')}
<div class="prose" style="max-width:var(--container-article);margin:0 auto">
<p>理由は3つあります。</p>
<p>1つ目は、他社の都合で止まらないからです。広告は、媒体の規約によって停止されることがあり、弊社も自社の広告アカウントを2度停止されました。一方で、面談で決まる件数を増やす仕事は、他社の規約に左右されません。</p>
<p>2つ目は、広告費を足さずに始められるからです。すでにある面談の成約率が上がれば、リードを増やさなくても売上が増えます。</p>
<p>3つ目は、広告費を無駄にしないためです。広告の反応がよくても、面談で決まらなければ売上にはつながりません。<b>そのため、面談で決まる流れができるまでは、広告費を増やすことをおすすめしていません。</b></p>
<p>ご商談の改善から始める場合、最初の2〜3ヶ月は、広告を止めたまま進めることもできます。これまで決まらなかったお客様や、眠っているリストから掘り起こすほうが、早く数字が出ることがあります。</p>

<p>広告の前に確かめる数字は、<a class="ex-ul" href="three-numbers.html">面談の3つの数字</a>（来場率・成約率・決まらなかった方のその後）にまとめています。</p>
</div></div></section>

<section class="sec bg-alt"><div class="wrap">
<h2 class="ex-ctitle">弊社が一緒につくる、3つの状態</h2>
<div class="circles">
<div><b>決まる</b><span>すでにある面談で、<br>決まる件数が増える</span></div>
<div><b>貯まる</b><span>これから入るリードが、<br>御社のリストとして貯まる</span></div>
<div><b>残る</b><span>何を試し、何が分かったかが、<br>御社の中に残る</span></div>
</div></div></section>

<section class="sec--lg"><div class="wrap">
<div class="feat"><div class="feat__media">{fig_same()}</div><div>{numh('01', '特長①', 'すでにある商談から入る', 'h2')}
<div class="prose"><p>最初の2週間で、現在のご商談（録画・トークスクリプト・資料のいずれか）を拝見し、改善点を3つまで書面でお渡しします。リードを増やさずに売上を変えられる余地が、まずそこにあることが多いからです。</p></div>
{more('サービスの進め方を見る', 'service.html#flow')}</div></div>
<div class="feat feat--rev"><div class="feat__media">{fig_fee()}</div><div>{numh('02', '特長②', '増えた売上からだけ、<br>成果報酬をいただく', 'h2')}
<div class="prose"><p>広告運用の対価を「広告費の◯%」でいただく形にすると、運用する側は「広告費を上げてください」と言いやすくなります。月額のほかは、弊社が担当した経路から増えた売上の一部だけをいただきます。御社だけがリスクを負う形にはしたくないと考えているためです。</p>
<p>一方で、完全な成果報酬にはしていません。そうすると、最短で数字が出る施策しか打てなくなり、リストの育成のように時間のかかる打ち手が後回しになるためです。月額の運用費は、その時間のかかる仕事にも取り組むためのものです。</p></div>
{more('マーケティング支援の料金と契約', 'price.html')}</div></div>
<div class="feat"><div class="feat__media">{fig_record()}</div><div>{numh('03', '特長③', 'やり方が御社に残る', 'h2')}
<div class="prose"><p>ご契約が終わったあとに何も残らず、ゼロからやり直しになることは避けなければならないと考えています。そのため毎週、仮説を立て、試し、分かったことを記録に残します。</p>
<p>いずれ弊社がいなくても回る状態になれば、その時は離れていただいて構いません。</p></div></div></div>
</div></section>

<section class="sec bg-alt"><div class="wrap">
{dash('毎週15分、オンラインでお会いします')}
<div class="prose" style="max-width:var(--container-article);margin:0 auto">
<p>裏で作業を進めていても、お伝えしなければ御社からは見えません。そのため毎週15分、顔を合わせてお伝えします。</p>
<p>報告には、弊社がお約束したことの期限と状況も書きます。</p>
</div></div></section>

<section class="sec" id="systems"><div class="wrap">
{rule('自社でも、<wbr>同じことをしています')}
<p class="lead-c">弊社は、提案する仕組みを自社の事業でも使っています。以下は、弊社の業務で実際に稼働しているものです。この表の仕組みをそのまま販売しているわけではありません。同じような仕組みづくりは、AI経営改善でお手伝いしています。</p>
<div class="tbl-wrap mt-40"><table class="tbl tbl--stack"><tbody>{''.join(f'<tr><th>{n}</th><td>{d}</td></tr>' for n, d in SYSTEMS)}</tbody></table></div>
</div></section>

<section class="sec bg-alt"><div class="wrap">
{dash('複数の事業を、<br class="sp">同時には進めません')}
<div class="prose" style="max-width:var(--container-article);margin:0 auto">
<p>いくつもの事業や商品を同時に進めると、どの施策が効いたのか判別できなくなります。まず1つで数字をつくり、再現できることを確かめたうえで、ほかへ広げます。</p>
<p>想定どおりに運ばなかった場合も、1つであれば早い段階で気づき、止められます。</p>
</div></div></section>

<section class="sec"><div class="wrap">
{rule('代表')}
<div class="rep" style="margin-top:0">
{photo(False)}
<div><div class="rep__roman">TOMOHIRO IKAI</div><p class="rep__name">猪飼 智弘</p><div class="rep__title">株式会社エクスネット 代表取締役／商談の伴走者</div>
{REP_BIO}
<div class="ex-tags"><span class="ex-tag">#商談の改善</span><span class="ex-tag">#LINE導線</span><span class="ex-tag">#UTAGE</span><span class="ex-tag">#ハウスリスト</span><span class="ex-tag">#成果報酬</span></div>
{more('代表メッセージを読む', 'message.html')}</div></div>
</div></section>

<section class="sec bg-alt"><div class="wrap">{dlbar()}</div></section>
'''
doc('approach.html', '考え方', approach, 'approach')

# ====================================================================
# 会社情報
# ====================================================================
def news_list():
    """お知らせの一覧。外部リンクは別タブで開く。"""
    li = []
    for d, text, url, _, _ in NEWS:
        body = (f'<a class="ex-ul" href="{url}" target="_blank" rel="noopener">{text}</a>' if url else f'<span>{text}</span>')
        li.append(f'<li><time datetime="{d}">{d.replace("-", ".")}</time>{body}</li>')
    return '<ul class="ex-news">' + ''.join(li) + '</ul>'


def news_llms():
    """llms.txt の「外部での紹介」。"""
    out = ''
    for d, _, url, title, media in NEWS:
        if url and title:
            y, m, dd = d.split('-')
            out += f'- [{title}]({url})（{int(y)}年{int(m)}月{int(dd)}日、{media}）\n'
    return out


company = f'''
{phead([('ホーム', 'index.html'), ('会社情報', None)], 'COMPANY', '会社情報', 'AI導入による経営の改善支援と、マーケティングの伴走支援を行う会社です。<br>株式会社エクスネットの会社概要と、代表をご紹介します。')}
<section class="sec" style="padding-top:0"><div class="wrap">
{rule('会社概要', True)}
<dl class="ex-dl">
<dt>会社名</dt><dd>株式会社エクスネット（Exnet Co., Ltd.）</dd>
<dt>法人番号</dt><dd>3180001101495</dd>
<dt>設立</dt><dd>2011年6月1日</dd>
<dt>所在地</dt><dd>〒102-0083 東京都千代田区麹町1-4-4 ZENITAKA ANNEX</dd><dt>最寄り駅</dt><dd>東京メトロ半蔵門線 半蔵門駅から徒歩3分</dd>
<dt>代表者</dt><dd>代表取締役　猪飼 智弘</dd>
<dt>事業内容</dt><dd>マーケティング支援事業（講座・スクール・コンサルティング・士業等の事業者を対象とした、商談の改善、LINE・UTAGEを用いた顧客導線の設計、顧客リストの活用、広告運用の伴走支援）<br><a class="ex-ul dl-link" href="ai-keiei.html">AI経営改善事業</a>（AI導入による経営の改善支援、業務用AI・システムの開発）</dd>
<dt>電話番号</dt><dd>03-6262-1694</dd>
<dt>メール</dt><dd><a class="ex-ul" href="mailto:info@exnet.biz">info@exnet.biz</a></dd>
<dt>所属団体</dt><dd><a class="ex-ul" href="https://www.tokyo-cci.or.jp/" target="_blank" rel="noopener">東京商工会議所</a>（会員）<br><a href="https://www.tokyo-cci.or.jp/" target="_blank" rel="noopener" style="display:inline-block;margin-top:var(--space-12)"><img src="https://www.tokyo-cci.or.jp/link/img/banner200px.jpg" width="200" height="60" alt="東京商工会議所" loading="lazy"></a></dd>
<dt>セキュリティ</dt><dd>独立行政法人情報処理推進機構（IPA）「SECURITY ACTION」二つ星 自己宣言（2026年12月）<br><a class="ex-ul dl-link" href="security.html">情報セキュリティ基本方針</a></dd>
<dt>沿革</dt><dd><ul class="hist"><li><span>2011年6月</span><span>愛知県名古屋市にて設立（ウェブ制作事業）</span></li><li><span>2012年5月</span><span>自社講座の販売を開始</span></li><li><span>2016年4月</span><span>自社システムの開発を開始</span></li><li><span>2018年8月</span><span>集客の仕組みづくりを自社で開始</span></li><li><span>2020年7月</span><span>パートナー企業との物販講座の運営を開始</span></li><li><span>2023年8月</span><span>本社を東京都千代田区麹町へ移転</span></li><li><span>2025年3月</span><span>マーケティングの伴走支援事業を開始</span></li></ul></dd>
</dl>
<div class="map mt-64"><iframe src="https://maps.google.com/maps?q=%E6%9D%B1%E4%BA%AC%E9%83%BD%E5%8D%83%E4%BB%A3%E7%94%B0%E5%8C%BA%E9%BA%B9%E7%94%BA1-4-4%20ZENITAKA%20ANNEX&amp;z=17&amp;hl=ja&amp;output=embed" title="株式会社エクスネットの地図" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div><p class="map-note">東京メトロ半蔵門線 半蔵門駅から徒歩3分　<a class="ex-ul" href="https://www.google.com/maps/search/?api=1&amp;query=%E6%9D%B1%E4%BA%AC%E9%83%BD%E5%8D%83%E4%BB%A3%E7%94%B0%E5%8C%BA%E9%BA%B9%E7%94%BA1-4-4%20ZENITAKA%20ANNEX" target="_blank" rel="noopener">Googleマップで開く</a></p>
</div></section>

<section class="sec bg-alt" id="news"><div class="wrap">
{rule('お知らせ', True)}
{news_list()}
</div></section>

<section class="sec"><div class="wrap">
{rule('代表紹介', True)}
<div class="bio">{photo(False)}
<div><div class="bio__title">代表取締役／商談の伴走者</div><p class="bio__name">猪飼 智弘</p><div class="rep">{REP_BIO}</div>
<div class="mt-24">{more('代表メッセージを読む', 'message.html')}</div></div></div>
<div class="rows">
<a class="ex-row" href="message.html"><span>代表メッセージ</span>{circle()}</a><a class="ex-row" href="mission.html"><span>PMVV</span>{circle()}</a>
<a class="ex-row" href="#news"><span>お知らせ</span>{circle()}</a><a class="ex-row" href="privacy.html"><span>プライバシーポリシー</span>{circle()}</a>
<a class="ex-row" href="dx.html"><span>DX戦略</span>{circle()}</a><a class="ex-row" href="security.html"><span>情報セキュリティ基本方針</span>{circle()}</a>
</div></div></section>
'''
company = company.replace('<div class="rep">' + REP_BIO + '</div>', REP_BIO.replace('<ul>', '<ul class="list-dash">'))
doc('company.html', '会社情報', company, 'company')

# ====================================================================
# PMVV
# ====================================================================
mission = f'''
{phead([('ホーム', 'index.html'), ('会社情報', 'company.html'), ('PMVV', None)], 'COMPANY', 'PMVV', 'ご一緒する前に、エクスネットが何を大事にし、どう判断する会社かを確かめていただくためのページです。', False)}
<section class="sec" style="padding-top:0"><div class="wrap wrap--narrow reading">
<h2 class="part"><small>PURPOSE</small>存在意義</h2><h3>「届ける力」で、社会を1ミリ前へ</h3>
<p>よい商品やサービスも、必要な人に届かなければ使っていただけません。そのため弊社は、面談で販売する価値ある商品・サービスが、必要な人に届くまでの流れを仕組みにしています。</p>
<h2 class="part"><small>MISSION</small>使命</h2><h3>私たちは中小企業の可能性を引き出し、リスクを抑えながら成果を生み出す仕組みを共につくります。</h3>
<p>「リスクを抑えながら」は、弊社が自社の広告アカウントを2度停止された経験にもとづいています。そのため、広告を増やす前に、いまある商談で決まる件数から見直しています。</p>
<h2 class="part"><small>VISION</small>目指す姿</h2><h3>私たちは、成果と想いを届けることにこだわり、選ばれ続けるブランドを目指します。</h3>
<p>選ばれ続けるとは、支援が終わったあとも、お客様の社内に判断の基準が残り、また相談したいと思っていただけることだと考えています。</p>
<h2 class="part"><small>VALUE</small>大切にしていること</h2>
<h3><span class="h3-no">01</span><span>好奇心を原動力に成長する</span></h3>
<p>ウェブ制作から始まり、自社講座、自社システム、集客の仕組みへと、試しながら仕事の幅を広げてきました。</p>
<h3><span class="h3-no">02</span><span>物事を多角的に捉え、プラス面に着目し行動する</span></h3>
<p>足りないものを探す前に、いまある商談とリストで決まる件数から見ます。</p>
<h3><span class="h3-no">03</span><span>遠回りを恐れず、着実に前進する</span></h3>
<p>毎週、何を試し、何が分かったかを記録に残します。その記録を、次の判断に使える形で残していきます。</p>
<h3><span class="h3-no">04</span><span>相手の立場に立ち、価値をわかりやすく伝えることを大切にする</span></h3>
<p>報告は、社内の誰が読んでも次に何をするかが分かる形でお渡しします。</p>
<div class="end-links">{more('代表メッセージを読む', 'message.html')}{more('考え方を見る', 'approach.html')}</div>
</div></section>
'''
doc('mission.html', 'PMVV', mission, 'company')

# ====================================================================
# 代表メッセージ
# ====================================================================
msg = [
 ('飲食業界から、31歳で独立しました', [
  '20代は、ウェブとは関係のない飲食業界で、昼夜が逆転した生活のなか1日12〜13時間働く毎日でした。この働き方を長く続けるのは難しいと考え、2011年6月、31歳のときに名古屋で会社を設立したのが、エクスネットの始まりです。',
  '創業時は資金も特別なスキルもなく、在庫を抱えることや自社で商品を開発することはできない状況でした。そのなかで選んだのが、自分の手と足を動かして提供できる、形のない仕事です。最初のご依頼は、飲食業界時代にお世話になった経営者の方からいただいたホームページの制作で、当初はすべての業務を一人で担っていました。',
  'その後は自社で講座をつくって販売するようになり、広告を使わずに講座が売れ、その売上で会社が成り立っていた時期もあります。パートナーと物販の講座を運営したこともあり、現在ご支援している経営者の皆様と同じく、自ら商品を販売する立場で事業を営んできました。']),
 ('自社の広告アカウントを2度停止された経験', [
  '弊社は過去に、自社の広告アカウントを2度停止されています。いずれも運営会社の判断によるもので、売上は大きく落ち込みましたが、弊社の側から打てる手はありませんでした。',
  '広告やLINEのアカウントは、規約を守っていても停止される場合があります。一方で、すでにある商談と、自社で保有しているリストは、他社の都合に左右されません。そのため、お客様のご支援においても、広告を増やす前に商談と導線の見直しから着手しています。']),
 ('経営者の方に、本当に必要な仕事へ集中できる時間を', [
  '中小企業の経営者は、日々の作業に多くの時間をとられています。私自身も、創業から長く同じ状況でした。',
  '本来、経営者にしかできない仕事は、人と直接会って関係を築くことと、数字を見て判断することだと考えています。しかし実際には、広告の運用や社内の作業に追われ、そうした仕事に十分な時間をとれていない方が少なくありません。',
  'その時間を経営者の方に取り戻していただくことが、私がこの仕事を続けている理由です。そのために弊社では、すでにある商談からのご成約を増やすご支援と、日々の作業をAIに任せる仕組みづくりを行っています。']),
 ('AIに任せて、人に会う時間をつくっています', [
  '15年会社をやってきて、オンラインのことばかり考えてきました。人に会いに行ったほうがいいと分かっていながら、日々の業務に追われて、なかなか腰が上がりませんでした。2年前、3年前は、やりたくてもやれなかったことです。',
  'この1年で、毎月の経理や、打ち合わせの記録の整理、文章の下書きをAIに任せられるようになりました。それで時間が空き、2026年になってようやく、経営者の交流会に出るようになりました。',
  'これからの2年も、社内の作業をデータとAIに任せる仕組みを整え、空いた時間で人に会いに行きます。何をどう変えるかと、進み具合を確かめる数字は、<a class="ex-ul" href="dx.html">DX戦略</a>のページにまとめました。']),
 ('ご一緒するうえで決めていること', [
  '業務の丸投げはお受けしていません。商品を販売し、お客様と直接お話しされるのは経営者ご自身であり、すべてを外部に任せると、契約が終了したときに最もお困りになるのはお客様だからです。役割を分担し、どの数字を見てどう判断するかがお客様の社内に残る形でご支援します。',
  '報酬は、広告費の一定割合ではいただきません。成果報酬は弊社が担当した経路からご成約があった場合にのみいただき、契約は6ヶ月ごとに区切って、継続の可否はお客様にご判断いただいています。',
  'お受けするお客様の数は、私が毎週お会いできる範囲に限っています。すべてのご支援に私が直接関わり、調査や資料の下書きにはAIを活用していますが、どこを改善するかの判断と、その提案への責任は私が担います。くわしくは<a class="ex-ul" href="approach.html">考え方</a>と<a class="ex-ul" href="price.html">料金と契約</a>のページにまとめています。']),
 ('毎週、数字を確かめて改善しています', [
  '創業から15年が経ちましたが、実行してみなければ分からないことは今もあります。そのため、「必ずこうなります」というお約束はしていません。',
  '弊社では毎週数字を確認し、詰まっている箇所を一つ見つけて改善し、その結果を翌週の数字で確かめています。すでにある商談でのご成約が少し増えるだけでも、売上には大きな差が出ます。',
  '今後も、お客様と同じ数字を見ながらご支援してまいります。'])]
message = f'''
{phead([('ホーム', 'index.html'), ('会社情報', 'company.html'), ('代表メッセージ', None)], 'COMPANY', '代表メッセージ', '経営者の方に、本当に必要な仕事へ集中できる時間を取り戻していただきたいと考えています。', False)}
<section class="sec" style="padding-top:0"><div class="wrap wrap--narrow reading">
{photo()}
{''.join(f'<h2 class="as-h3">{h}</h2>' + ''.join(f'<p>{p}</p>' for p in ps) for h, ps in msg)}
<div class="sign">2026年12月25日 更新<br>株式会社エクスネット<br>代表取締役／商談の伴走者<b>猪飼 智弘</b></div>
<div class="end-links">{more('考え方を見る', 'approach.html')}{more('料金と契約を見る', 'price.html')}{more('PMVV', 'mission.html')}</div>
</div></section>
'''
doc('message.html', '代表メッセージ', message, 'company')

# ====================================================================
# 事例一覧・事例詳細
# ====================================================================
case = f'''
{hero([('ホーム', 'index.html'), ('事例', None)], '事例', 'お客様の支援と、弊社自身の取り組みの記録です。<br class="pc">数字は実数で、数え方は各事例のページに書いています。', False)}
<section class="sec"><div class="wrap">
{dlbar()}
<div class="cards mt-64">{case_cards('h2')}</div>
<p class="note mt-64">お客様の事例は、社名を伏せ、業種だけを載せることにご了解をいただいています。数字は実数で、将来の成果を約束するものではありません。</p>
</div></section>
'''
doc('case.html', '事例', case, 'case')

case1 = f'''
<div class="ex-article"><div class="ex-article__box" style="max-width:var(--container)"><div style="max-width:var(--container-article);margin:0 auto">
{crumb([('ホーム', 'index.html'), ('事例', 'case.html'), ('843通の問い合わせフォーム営業から', None)])}
<div class="ex-ccard__cat">弊社自身の取り組み</div>
<h1>843通の問い合わせフォーム営業から、面談11件・ご成約2件</h1>
<div class="case-co">弊社自身（マーケティングの伴走支援）</div>
<div class="h-ov">プロジェクト概要</div>
{ov_table([('商品の単価', '約50万円'), ('導線', '個別メッセージ → 資料請求 → 面談 → ご成約'), ('送付数', '843通'), ('資料請求', '27件（3.2%）'), ('面談', '11件（1.3%）'), ('ご成約', '2件'), ('売上', '約100万円')])}
<div class="seebox"><div class="seebox__h">この数字の見方について</div><p>弊社自身の営業の数字で、お客様の事例ではありません。送付先は、弊社がお役に立てそうな会社に絞っています。面談のなかで、弊社の支援が合わないと判断した会社にはお断りしました。同じ数字がほかの業種や商品で出るとは限りません。</p></div>
<h2>自社で試した理由</h2>
<p>弊社は、お客様に「広告だけに頼らない集客の入り口」をおすすめしています。おすすめする以上、まず自社で試して、数字を確かめることにしました。</p>
<h2>何をしたか</h2>
<p>一斉に同じ文面を送るのではなく、相手の会社を調べ、その会社に向けた文面を1通ずつ用意しました。調べものと下書きには自社の仕組みを使い、送る前には必ず人が目を通しています。</p>
<h2>どうなったか</h2>
<p>843通を送り、27件の資料請求、11件の面談、2件のご成約につながりました。1,000通に届く前にご成約が生まれたことで、この入り口が弊社の事業でも使えることが分かりました。</p>
<h2>お客様の支援にどう生かしているか</h2>
<p>このやり方は、お客様のハウスリストへの働きかけにも使っています。これまでに失注したお客様にも、その方の状況に合わせた言葉で、もう一度ご連絡します。</p>
{rel_cols(['column-lost-deals.html', 'column-platform-risk.html'])}
<div class="end-links">{more('考え方を見る', 'approach.html#systems')}{more('マーケティング支援', 'service.html')}{more('マーケティング支援の料金と契約', 'price.html')}</div>
</div></div></div>
'''
doc('case-exnet-form-dm.html', '843通の問い合わせフォーム営業から', case1, 'case')

def case_page(fname, crumb_t, cat, h1, pills, thead, tbody, seebox, secs, links, cols=()):
    b = f'''
<div class="ex-article"><div class="ex-article__box" style="max-width:var(--container)"><div style="max-width:var(--container-article);margin:0 auto">
{crumb([('ホーム', 'index.html'), ('事例', 'case.html'), (crumb_t, None)])}
<div class="ex-ccard__cat">{cat}</div>
<h1>{h1}</h1>
<div class="case-co">{pills[0]}</div>
<div class="h-ov">プロジェクト概要</div>
{ov_table(pills[1:] + list(zip(thead, tbody)))}
<div class="seebox"><div class="seebox__h">この数字の見方について</div><p>{seebox}</p></div>
{''.join(f'<h2>{h}</h2>' + ''.join(p if p.startswith('<') and not p.startswith(('<b>', '<strong>')) else f'<p>{p}</p>' for p in ps) for h, ps in secs)}
{rel_cols(cols) if cols else ''}
<div class="end-links">{''.join(more(l, h) for l, h in links)}</div>
</div></div></div>
'''
    doc(fname, crumb_t, b.replace('<div class="ex-numh__sub"></div>', ''), 'case')

case_page('case-edu.html', '高単価の教育サービス', 'お客様の事例',
  '高単価の教育サービスで、予約した面談に来てくださる割合が31.3%から63.2%に',
  ['高単価の教育サービス（個人のお客様向け）', ('期間', '6ヶ月'), ('弊社の役割', 'Facebook広告の運用と、支援全体')],
  ['期間', '売上', '広告費', 'LINE登録', 'ご成約'],
  ['6ヶ月', '1,206万円', '約412万円', '954件', '17件（面談で）'],
  'お客様の事例です。社名を伏せ、業種だけを載せることにご了解をいただいています。「広告費に対する売上」は、売上を広告費で割った値（ROAS）です。同じ数字がほかの業種や商品で出るとは限りません。',
  [('はじめの状態', ['ご一緒し始めたとき、予約した面談に実際に来てくださる方は、3人に1人ほど（31.3%）でした。月の売上は、その月の広告費の90%で、広告費を下回っていました。']),
   ('何をしたか', ['6ヶ月間、Facebook広告の運用と、その先のご支援をご一緒しました。']),
   ('どうなったか', ['予約した面談に来てくださる割合は、31.3%から63.2%になり、2人に1人を超えました。月の広告費に対する売上は90%から始まり、期間中に466%まで上がった月がありました。',
     '<div class="tbl-wrap"><table><thead><tr><th>見た数字</th><th>開始時</th><th>期間中</th></tr></thead><tbody>'
     '<tr><td>予約した面談に、来てくださった割合</td><td>31.3%</td><td>63.2%</td></tr>'
     '<tr><td>月の広告費に対する売上（ROAS）</td><td>90%</td><td>466%</td></tr></tbody></table></div>',
     '数字が整ってきた後半の3ヶ月は、広告費に対する売上が328%、月の売上は平均259万円でした。']),
   ('この事例から言えること', ['広告で集めた方が面談に来てくださらなければ、その分の広告費は売上につながりません。来てくださる割合が2倍になれば、同じ広告費のままで、お話しできる方が2倍になります。'])],
  [('考え方を見る', 'approach.html'), ('マーケティング支援', 'service.html'), ('マーケティング支援の料金と契約', 'price.html')], ['column-no-show.html', 'column-line-consult.html'])

case_page('case-exnet-btob.html', '弊社自身の高単価サービス', '弊社自身の取り組み',
  '弊社自身の高単価サービスで、面談95件からご成約13件、売上1,602万円',
  ['弊社自身（法人向けの高単価サービス）', ('期間', '2025年度（1商材）')],
  ['期間', '面談の予約', '面談', 'ご成約', '売上', 'ご成約1件あたり', '広告費'],
  ['2025年度', '125件', '95件（76%）', '13件', '1,602万円', '平均 約123万円', '約188万円'],
  '弊社自身の数字で、お客様の事例ではありません。2025年度に販売した1つの商品の数字です。同じ数字がほかの業種や商品で出るとは限りません。',
  [('自社の数字を載せている理由', ['弊社は、お客様におすすめすることを、先に自社の商品で確かめています。これは、そのうちの1つの商品の、2025年度の数字です。']),
   ('どうなったか', ['面談のご予約は125件で、そのうち95件（76%）の方が実際に面談に来てくださいました。そこから13件のご成約につながり、売上は1,602万円でした。ご成約1件あたりの平均は約123万円です。広告費は約188万円で、売上は広告費の約8.5倍（ROAS 約854%）です。']),
   ('お客様の支援にどう生かしているか', ['面談の予約、実際の面談、ご成約の3つを、毎月同じ形で数えています。お客様の支援でも、この3つの数字を毎週の報告に載せ、どこで止まっているかを一緒に見ます。'])],
  [('考え方を見る', 'approach.html'), ('マーケティング支援', 'service.html'), ('マーケティング支援の料金と契約', 'price.html')], ['column-cost-per-meeting.html', 'column-before-ads.html'])


# ====================================================================
# 資料請求・無料相談・送信完了
# ====================================================================
SRC = '<option value="">選んでください</option><option>DM</option><option>ご紹介</option><option>検索</option><option>SNS</option><option>その他</option>'
PRICE_OPT = '<option value="">選んでください</option><option>30万円未満</option><option>30万〜100万円</option><option>100万円以上</option>'
def checks(name, items): return '<span class="checks">' + ''.join(f'<label><input type="checkbox" name="{name}" value="{i}"> {i}</label>' for i in items) + '</span>'
CH = ['紹介', '広告', 'SNS', 'LINE・メルマガ', 'セミナー', 'その他']
def steps_bar(): return '<div class="ex-steps" aria-hidden="true"><i class="is-current">1</i><span>ご連絡先</span><i>2</i><span>会社のこと</span><i>3</i><span>ご相談の内容</span></div>'

FORM_JS = '''<script>
(function(){var f=document.querySelector('form[data-steps]');if(!f)return;var ps=f.querySelectorAll('[data-step]'),dots=f.querySelectorAll('.ex-steps i'),n=0;
function show(i,first){n=i;ps.forEach(function(p,k){p.hidden=k!==i});dots.forEach(function(d,k){d.classList.toggle('is-current',k===i)});if(first)return;var r=f.getBoundingClientRect();if(r.top<0)f.scrollIntoView({block:'start'});var h=f.querySelector('[data-step]:not([hidden]) input,[data-step]:not([hidden]) select');if(h)h.focus({preventScroll:true});}
function ok(p){var good=true;p.querySelectorAll('.field-err').forEach(function(e){e.remove()});
p.querySelectorAll('[required]').forEach(function(el){var bad=el.type==='checkbox'?!el.checked:!el.value.trim();if(bad){good=false;var s=document.createElement('span');s.className='field-err';s.textContent=el.type==='checkbox'?'同意いただくと送信できます':el.tagName==='SELECT'?'選んでください':'入力してください';el.closest('label').appendChild(s);}});
var g=p.querySelector('[data-need-one]');if(g&&!g.querySelector('input:checked')){good=false;var s=document.createElement('span');s.className='field-err';s.textContent='1つ以上選んでください';g.appendChild(s);}return good;}
f.querySelectorAll('[data-next]').forEach(function(b){b.addEventListener('click',function(){if(ok(ps[n]))show(n+1)})});
f.querySelectorAll('[data-back]').forEach(function(b){b.addEventListener('click',function(){show(n-1)})});
var fit=f.querySelector('.fit');if(fit){var pr=f.querySelector('#c-price'),sl=f.querySelector('#c-sell');function chk(){fit.hidden=!(pr.value==='30万円未満'||(sl&&sl.value==='no'))}pr.addEventListener('change',chk);if(sl)sl.addEventListener('change',chk);}
f.addEventListener('submit',function(e){e.preventDefault();if(!ok(ps[n]))return;var hp=f.querySelector('[data-hp]');if(hp&&hp.value){location.href=f.getAttribute('data-thanks')+'#hp';return}if(f.getAttribute('data-endpoint')&&window.exIntake){window.exIntake(f);return}if(hp)hp.disabled=true;if(f.getAttribute('action'))f.submit();else location.href=f.getAttribute('data-thanks');});show(0,true);})();
</script>'''

SLOT_JS = '''<script>
(function(){var ss=document.querySelectorAll('select[data-slot]');if(!ss.length)return;var W='日月火水木金土',T=['10:00','11:00','13:00','14:00','15:00','16:00','17:00'],d=new Date(),k=0,o='';d.setHours(0,0,0,0);
while(k<12){d.setDate(d.getDate()+1);var w=d.getDay();if(w===0||w===6)continue;k++;if(k<2)continue;var md=(d.getMonth()+1)+'月'+d.getDate()+'日（'+W[w]+'）';o+='<optgroup label="'+md+'">'+T.map(function(t){return '<option>'+md+' '+t+'〜</option>'}).join('')+'</optgroup>';}
ss.forEach(function(s){s.insertAdjacentHTML('beforeend',o)});})();
</script>'''

# 資料請求の受付先（2026-11-16 スパム対策）。フォームは UTAGE に直接送らず、Google Apps Script のウェブアプリ
# （tools/forms/download-intake.gs）に送り、そこで reCAPTCHA などを確かめてから UTAGE に登録する。
# UTAGE の受付先はアプリ側の設定にだけ置き、ここやページには書かない。空にするとフォームを止めて、メールでの受付案内を出す。
DOWNLOAD_ENDPOINT = 'https://script.google.com/macros/s/AKfycbxxcIOFhz_vhDh3d60I4xhYSD9Ta6359wLD2HfGckIepJmb6f00YiU5M6NUSnTe6kWg/exec'
RECAPTCHA_SITE_KEY = '6LcDHiMuAAAAAEd_r8ADWjzYVICPgaRXEUwkY61R'
DOWNLOAD_FORM = '''<form class="ex-form" data-endpoint="__ENDPOINT__" data-steps data-thanks="thanks-download.html" novalidate>
<p class="ex-form__note">4項目だけ、30秒ほどで終わります。</p>
<div data-step>
<label class="ex-field" for="d-name">お名前 <em>*</em><input id="d-name" name="name" autocomplete="name" required></label>
<label class="ex-field" for="d-mail">メールアドレス <em>*</em><input id="d-mail" type="email" name="mail" autocomplete="email" required></label>
<label class="ex-field" for="d-co">会社名 <em>*</em><input id="d-co" name="company" autocomplete="organization" required></label>
<label class="agree" for="d-agree"><input id="d-agree" type="checkbox" required> <span><a href="privacy.html" target="_blank" rel="noopener">個人情報の取り扱い</a>に同意する <em style="color:var(--required);font-style:normal">*</em></span></label>
<div class="ex-hp" aria-hidden="true"><label for="d-hp">確認用（入力しないでください）<input id="d-hp" name="ex_confirm" tabindex="-1" autocomplete="off" data-hp></label></div>
<button type="submit" class="ex-submit">資料を受け取る</button>
<p class="ex-form__note ex-recaptcha">このフォームは reCAPTCHA で保護されており、Google の<a href="https://policies.google.com/privacy" target="_blank" rel="noopener">プライバシーポリシー</a>と<a href="https://policies.google.com/terms" target="_blank" rel="noopener">利用規約</a>が適用されます。</p>
<p class="ex-form__note" data-send-err hidden>送信できませんでした。時間をおいてもう一度お試しいただくか、お名前と会社名を添えて info@exnet.biz までメールでお知らせください。</p></div>
</form>'''
DOWNLOAD_FORM = DOWNLOAD_FORM.replace('__ENDPOINT__', DOWNLOAD_ENDPOINT)
DOWNLOAD_PAUSED = '''<div class="ex-form" data-paused>
<p class="ex-form__note">ただいま、フォームからの資料請求を一時的に停止しています。ご不便をおかけして申し訳ありません。</p>
<p class="ex-form__note">資料をご希望の方は、お名前と会社名を添えて <a href="mailto:info@exnet.biz?subject=%E3%82%B5%E3%83%BC%E3%83%93%E3%82%B9%E8%B3%87%E6%96%99%E3%81%AE%E3%81%94%E8%AB%8B%E6%B1%82">info@exnet.biz</a> までメールでお知らせください。担当から資料をお送りします。</p>
</div>'''
INTAKE_JS = ('<script src="https://www.google.com/recaptcha/api.js?render=' + RECAPTCHA_SITE_KEY + '" async defer></script>\n<script>\n'
 "window.exIntake=function(f){var b=f.querySelector('.ex-submit'),er=f.querySelector('[data-send-err]'),hp=f.querySelector('[data-hp]'),t=b.textContent;"
 "er.hidden=true;b.disabled=true;b.textContent='送信しています…';"
 "var d={name:f.querySelector('#d-name').value.trim(),mail:f.querySelector('#d-mail').value.trim(),company:f.querySelector('#d-co').value.trim(),ex_confirm:hp?hp.value:''};"
 "function fail(){b.disabled=false;b.textContent=t;er.hidden=false;}"
 "function post(tk){d.token=tk||'';fetch(f.getAttribute('data-endpoint'),{method:'POST',body:JSON.stringify(d)}).then(function(r){return r.json()}).then(function(j){if(j&&j.ok)location.href=f.getAttribute('data-thanks');else fail();}).catch(fail);}"
 "if(window.grecaptcha&&grecaptcha.ready){grecaptcha.ready(function(){grecaptcha.execute('" + RECAPTCHA_SITE_KEY + "',{action:'download'}).then(post,function(){post('')});});}else post('');};"
 "\n</script>")

download = f'''<div class="lp">
<div class="lp__body"><h1>サービス資料のご請求</h1>
<p>マーケティング支援の進め方と、料金・契約の条件を、図解入りの1冊にまとめました。社内で回覧しやすいPDFです。</p>
{'<p>ご入力いただいたメールアドレスに、資料をご覧いただけるページのご案内をすぐにお送りします。</p>' if DOWNLOAD_ENDPOINT else ''}
<h2>資料に入っていること</h2>
<ul class="list-dash"><li>商談から入る理由と、4つの打ち手の順番</li><li>伴走型と伴走＋実務型の違い</li><li>月額、成果報酬、契約期間の条件</li><li>最初の2週間でお渡しするもの</li></ul>
<h2>別の窓口</h2><p style="margin-top:var(--space-8)">いまのご商談を直接見てほしい方は</p>{more('無料相談へ', 'contact.html')}
<p style="margin-top:var(--space-24)">経理の作業を減らしたい方は</p>{more('経理のAI簡易診断（4問）へ', AI_SHINDAN_WEB + 'dl')}
</div>
{DOWNLOAD_FORM if DOWNLOAD_ENDPOINT else DOWNLOAD_PAUSED}'''
doc('download.html', '資料請求', download, lp=True, extra_js=FORM_JS + (INTAKE_JS if DOWNLOAD_ENDPOINT else ''))

contact = f'''<div class="lp">
<div class="lp__body"><h1>マーケティングの<wbr>無料相談<br><small style="font-size:16px;font-weight:500">オンライン45分</small></h1>
<p>45分で、予約・面談・ご成約の3つの数字を一緒に数え、いちばん取りこぼしの大きい1か所と、最初に試すことを1つお伝えします。数字が手元になくても大丈夫です。</p>
<p>ご契約を前提にしたご相談ではありません。お話を伺ったうえで、弊社ではお力になれないと判断した場合は、その旨をお伝えします。</p>
<p>お名前などをご入力のうえ、日時を選んでお申し込みください。</p>
<h2>45分の流れ</h2>
<ul class="list-dash"><li>0〜10分：予約・面談・ご成約の数字を一緒に確かめます</li><li>10〜30分：取りこぼしの多い段階の中身を見ます（予約後の連絡文、面談の流れなど）</li><li>30〜40分：最初に試すことを1つと、来月の数え方を決めます</li><li>40〜45分：弊社の支援が合うかどうかをお伝えします</li></ul>
<p class="note">数字は、<a class="ex-ul" href="sheet.html">商談歩留まり試算ツール</a>で先に出しておくこともできます。</p>
<p class="note">事前にご用意いただけると助かるもの：直近のご商談の録画、トークスクリプト、提案資料のいずれか1つ。なくてもご相談いただけます。</p>
<p class="note">ご相談は、記録のために録画させていただくことがあります。差し支える場合は、当日お申し付けください。</p>
<h2>別の窓口</h2><p style="margin-top:var(--space-8)">まずは資料で確かめたい方は</p>{more('資料請求へ', 'download.html')}
<p style="margin-top:var(--space-24)">AIに任せる最初の仕事を決めたい方は</p>{more('AI経営改善の無料相談へ', 'ai-keiei.html#contact')}
<p class="note">その他のお問い合わせ（取材・協業など）：<a class="ex-ul" href="mailto:info@exnet.biz">info@exnet.biz</a></p>
</div>
</div>'''
REF_JS = '<script>(function(){var s=document.getElementById("c-src"),w=document.getElementById("c-ref-wrap");if(s&&w)s.addEventListener("change",function(){w.hidden=s.value!=="ご紹介"});})();</script>'

# 予約は2段階（1画面目の入力内容を、UTAGEのファネルページの予約フォームに受け渡す）。仕組みは design/utage/booking/README.md
BOOK_SRC = 'https://ut.exnet.biz/p/sA61r06GNKyM'
opts = lambda xs: ''.join(f'<option>{x}</option>' for x in xs)
contact2 = contact[:-len("</div>")] + f'''<div class="book" data-book>
<div class="ex-form"><p class="ex-form__note">お客様の情報をご入力いただき、次の画面で日時を選ぶと、その場で予約が確定します。オンライン会議のURLは、確定のメールでお送りします。</p>
<p class="fit fit--static" data-from-sheet hidden>歩留まり試算からお越しいただき、ありがとうございます。「いちばんご相談したいこと」は「商談で決まる件数」にしてあります。コピーした結果は、当日の画面で一緒に見ますので、お手元にご用意ください。</p>
<p class="fit fit--static">弊社の支援が合うのは、販売単価30万円以上の商品・サービスを主に扱われている事業者様です。当てはまるか迷われた方は、先に資料請求でお確かめいただくこともできます。<br><a href="download.html">資料請求はこちら</a></p>
<div data-book-step>
<div class="ex-field-row"><label class="ex-field" for="b-sei">姓 <em>*</em><input id="b-sei" name="sei" autocomplete="family-name" required></label><label class="ex-field" for="b-mei">名 <em>*</em><input id="b-mei" name="mei" autocomplete="given-name" required></label></div>
<label class="ex-field" for="b-mail">メールアドレス <em>*</em><input id="b-mail" type="email" name="mail" autocomplete="email" required></label>
<label class="ex-field" for="b-tel">携帯番号 <em>*</em><input id="b-tel" type="tel" name="phone" autocomplete="tel" inputmode="tel" required></label>
<label class="ex-field" for="b-co">会社名 <em>*</em><input id="b-co" name="event_item01" autocomplete="organization" required></label>
<label class="ex-field" for="b-price">商品・サービスの単価 <em>*</em><select id="b-price" name="event_item02" required><option value="">選んでください</option>{opts(['30万円未満', '30万〜100万円', '100万円以上'])}</select></label>
<label class="ex-field" for="b-topic">いちばんご相談したいこと <em>*</em><select id="b-topic" name="event_item03" required><option value="">選んでください</option>{opts(['商談で決まる件数', 'リストの活用', '広告', '全体を見てほしい'])}</select></label>
<label class="agree" for="b-agree"><input id="b-agree" type="checkbox" required> <span><a href="privacy.html" target="_blank" rel="noopener">個人情報の取り扱い</a>に同意する <em style="color:var(--required);font-style:normal">*</em></span></label>
<button type="button" class="ex-submit" data-book-next>日時の選択へ進む</button></div>
<div class="book__who" data-book-who hidden><span data-book-name></span><button type="button" class="back" data-book-back>入力内容を修正する</button></div>
<p class="book__retry" data-book-retry hidden>お手数ですが、下の欄にお名前などをもう一度ご入力ください。</p></div>
<iframe class="book__cal" data-book-frame title="無料相談の日時の選択" hidden></iframe>
<p class="book__alt">日時の選択が表示されない場合は、<a href="{BOOK_SRC}" target="_blank" rel="noopener">予約ページを別の画面で開く</a>からお申し込みください。</p>
</div></div>'''
BOOK2_JS = open(os.path.join(os.path.dirname(__file__), 'book2.js')).read().replace('%SRC%', BOOK_SRC)
FROM_SHEET_JS = '<script>(function(){if(!/[?&]from=sheet\\b/.test(location.search))return;var t=document.getElementById("b-topic"),n=document.querySelector("[data-from-sheet]");if(t)t.value="商談で決まる件数";if(n)n.hidden=false;})();</script>'
doc('contact.html', 'マーケティングの無料相談（オンライン45分）', contact2, lp=True, extra_js=BOOK2_JS + FROM_SHEET_JS)

def thanks(fname, h1, body, links, skip):
    b = f'''{phead([('ホーム', 'index.html'), (h1, None)], 'THANK YOU', h1, body, False)}
<section class="sec" style="padding-top:0"><div class="wrap wrap--narrow"><div class="end-links" style="margin-top:0">{''.join(more(l, h) for l, h in links)}</div></div></section>'''
    doc(fname, h1, b, fcta_skip=skip)
MATERIAL_PDF = 'docs/exnet-service-guide_2026-12-29.pdf'   # 資料を差し替えるときは、版の日付を変えたファイル名で置き、ここを直す
b = f'''{phead([('ホーム', 'index.html'), ('資料請求', 'download.html'), ('資料をお送りしました', None)], 'THANK YOU', '資料をお送りしました', 'このまま下のボタンから、資料をご覧いただけます。<br class="pc">同じページのURLを、ご入力いただいたメールアドレスにもお送りしました。', False)}
<section class="sec" style="padding-top:0"><div class="wrap wrap--narrow"><div class="ex-phead__cta" style="justify-content:flex-start;margin-top:0"><a class="ex-btn ex-btn--primary" href="material.html?from=thanks">資料を開く<span class="ex-arrow">→</span></a></div>
<p class="note" style="margin-top:var(--space-16)">メールが届いていない場合は、迷惑メールのフォルダもご確認ください。</p>
<div class="end-links">{more('考え方を読む', 'approach.html')}{more('無料相談を申し込む', 'contact.html')}</div></div></section>'''
doc('thanks-download.html', '資料をお送りしました', b, fcta_skip='download')

# 資料ページ：お礼ページと自動返信メールから来る。検索には出さない
b = f'''{phead([('ホーム', 'index.html'), ('サービス資料', None)], 'SERVICE GUIDE', 'サービス資料', 'マーケティング支援の進め方と、料金・契約の条件をまとめた資料です（PDF、11ページ）。', False)}
<section class="sec" style="padding-top:0"><div class="wrap wrap--narrow">
<div class="ex-phead__cta" style="justify-content:flex-start;margin-top:0"><a class="ex-btn ex-btn--primary" href="{MATERIAL_PDF}" target="_blank" rel="noopener" data-material>資料を開く（PDF）<span class="ex-arrow">→</span></a></div>
<div class="material-note">
<p>資料をご請求いただき、ありがとうございます。代表の猪飼です。</p>
<p>この資料には、マーケティング支援の進め方と、料金・契約の主な条件を載せています。社内で回覧していただけるよう、11ページにまとめました。</p>
<p>読んでみて、御社の場合はどうなるのか気になったところがあれば、資料をお送りしたメールへのご返信か、無料相談で、遠慮なくお聞かせください。</p>
<p class="material-note__sign">株式会社エクスネット　代表取締役　猪飼 智弘</p></div>
<h2 class="material-h">資料に入っていること</h2>
<ul class="list-dash"><li>商談から入る理由と、4つの打ち手の順番</li><li>伴走型と伴走＋実務型の違い</li><li>月額、成果報酬、契約期間の条件</li><li>最初の2週間でお渡しするもの</li></ul>
<h2 class="material-h">いまのご商談を、直接見てほしい方は</h2>
<p>無料相談（オンライン45分）で、いまのご商談と導線を拝見し、どこから手を付けるとよいかをお伝えします。</p>
<div class="end-links" style="margin-top:var(--space-16)">{more('無料相談を申し込む', 'contact.html')}{more('マーケティング支援の料金と契約', 'price.html')}</div>
</div></section>'''
MATERIAL_JS = "<script>(function(){var a=document.querySelector('[data-material]');if(a)a.addEventListener('click',function(){if(window.gtag)gtag('event','open_material',{file:a.getAttribute('href')});});})();</script>"
doc('material.html', 'サービス資料', b, fcta_skip='download', extra_js=MATERIAL_JS)
thanks('thanks-contact.html', 'お申し込みありがとうございます', 'ご予約の内容と、オンライン会議のURLをメールでお送りしました。ご商談の録画や資料があれば、当日までにお送りいただけると、より具体的なお話ができます。',
       [('マーケティング支援の料金と契約', 'price.html'), ('代表メッセージを読む', 'message.html')], 'contact')

# ====================================================================
# プライバシーポリシー（たたき台）
# ====================================================================
POLICY = [
 ('1. 基本方針', ['株式会社エクスネット（以下「当社」）は、お客様からお預かりする個人情報の大切さを認識し、個人情報の保護に関する法律その他の法令を守り、以下の方針にもとづいて適切に取り扱います。'], None),
 ('2. 取得する個人情報', ['当社は、次の場面で、必要な範囲の個人情報を取得します。'],
  ['資料請求・無料相談のお申し込み：お名前、メールアドレス、電話番号、会社名、商品・サービスの単価、ご相談の内容、オンライン相談の録画と文字起こしなど',
   '経理のAI簡易診断のお申し込み：お名前、メールアドレス、診断の質問へのご回答',
   'ご契約とご支援：ご担当者様の連絡先、請求に必要な情報、ご提供いただく商談の録画・トークスクリプト・資料、面談数・成約数などの数字',
   'お問い合わせ：お名前、ご連絡先、お問い合わせの内容']),
 ('3. 利用目的', ['取得した個人情報は、次の目的の範囲で利用します。'],
  ['資料の送付、無料相談の日程調整と実施','ご契約にもとづく支援の提供、毎週の報告、月末のレビュー','料金のご請求と決済','お問い合わせへの回答','サービスやお知らせのご案内（ご不要の場合は、いつでも停止できます）','サービスの改善のための分析と、集計した結果の公表（個人や会社を特定しない形で行います）']),
 ('4. 第三者への提供', ['当社は、次の場合を除き、ご本人の同意なく個人情報を第三者に提供しません。'],
  ['法令にもとづく場合','人の生命、身体または財産の保護のために必要で、ご本人の同意を得ることが難しい場合','国の機関などが法令の定める事務を行うことに協力する必要がある場合']),
 ('5. 業務の委託', ['当社は、利用目的の達成に必要な範囲で、個人情報の取り扱いを外部に委託することがあります（例：フォームとメール配信のシステム、決済、打ち合わせの記録の整理や文章の下書きに使うAIのサービス、支援の実務を担う業務委託先）。委託先は、個人情報を適切に扱えることを確かめたうえで選び、必要な監督を行います。'], None),
 ('6. 安全管理', ['当社は、個人情報の漏えい、滅失または毀損を防ぐため、アクセスできる人の限定、パスワードの管理、委託先の監督など、必要で適切な措置をとります。お預かりした商談の録画や資料は、支援の目的以外には使いません。'], None),
 ('7. Cookie とアクセス解析', ['当サイトでは、利用状況を把握するため、Cookie を使ったアクセス解析を行う場合があります。取得する情報に、個人を特定するものは含まれません。Cookie は、ブラウザの設定で無効にできます。', '資料請求のフォームでは、機械による不正な送信を防ぐため、Google の reCAPTCHA を使っています。reCAPTCHA の利用には、Google のプライバシーポリシーと利用規約が適用されます。'], None),
 ('8. 開示・訂正・利用停止などのご請求', ['ご本人から、ご自身の個人情報の利用目的の通知、開示、訂正、追加、削除、利用停止、第三者への提供の停止を求められた場合は、ご本人であることを確かめたうえで、法令にもとづき速やかに対応します。ご請求は、下記の窓口までご連絡ください。'], None),
 ('9. このポリシーの変更', ['当社は、法令の改正や事業の変化にあわせて、このポリシーを変更することがあります。変更後の内容は、このページに掲載した時点から効力を持ちます。'], None),
]
pol_body = ''.join(f'<h2 class="as-h3">{h}</h2>' + ''.join(f'<p>{t}</p>' for t in ps) + (f'<ol class="items">' + ''.join(f'<li>{i}</li>' for i in li) + '</ol>' if li else '') for h, ps, li in POLICY)
privacy = f"""
{phead([('ホーム', 'index.html'), ('会社情報', 'company.html'), ('プライバシーポリシー', None)], 'PRIVACY POLICY', 'プライバシーポリシー', 'お預かりする個人情報の取り扱いについて、当社の方針をお伝えします。', False)}
<section class="sec" style="padding-top:0"><div class="wrap wrap--narrow reading policy">
{pol_body}
<h3>10. お問い合わせの窓口</h3>
<dl class="ex-dl"><dt>事業者</dt><dd>株式会社エクスネット</dd><dt>所在地</dt><dd>〒102-0083 東京都千代田区麹町1-4-4 ZENITAKA ANNEX</dd><dt>代表者</dt><dd>代表取締役　猪飼 智弘</dd><dt>電話番号</dt><dd>03-6262-1694</dd><dt>メール</dt><dd><a class="ex-ul" href="mailto:info@exnet.biz">info@exnet.biz</a></dd></dl>
</div></section>
"""
doc('privacy.html', 'プライバシーポリシー', privacy, 'company')

# ====================================================================
# 情報セキュリティ基本方針（IPA「SECURITY ACTION」二つ星の宣言に、外部への公開が要る）
# 個人情報の扱いはプライバシーポリシーに書き、ここには情報全般の守り方だけを書く。
# 制定日は公開した日に合わせる。中身を変えたら改定日を直す
# 公開するのは方針だけ（IPAの基本方針サンプルの型）。具体的な手順は社内の「情報セキュリティの決まり」に書き、ここには書かない
# ====================================================================
SECURITY_DATE = '2026年12月25日'
SECURITY_REVISED = '2026年12月27日'   # 公式な文体に改め、具体的な手順は社内の「情報セキュリティの決まり」に移した
SECURITY_LEAD = '株式会社エクスネット（以下「当社」）は、お客様からお預かりした情報および当社の情報資産を、事故・災害・犯罪などの脅威から守り、お客様ならびに社会の信頼に応えるため、以下の方針に基づき情報セキュリティに取り組みます。'
SECURITY = [
 ('1. 経営者の責任', ['当社は、代表取締役の主導のもと、組織的かつ継続的に情報セキュリティの改善・向上に努めます。'], None),
 ('2. 社内体制の整備', ['当社は、情報セキュリティの維持・改善のための体制を整備し、情報セキュリティ対策を社内の正式な規則として定めます。'], None),
 ('3. 情報資産の保護', ['当社は、取り扱う情報資産を適切に管理し、漏えい、滅失、改ざん、不正利用などを防ぐため、必要かつ適切な安全管理措置を講じます。'], None),
 ('4. 委託先の管理', ['当社は、業務を外部に委託する場合、情報セキュリティの水準を確認したうえで委託先を選定し、秘密保持の取り決めを交わし、適切に管理します。'], None),
 ('5. 生成AIの適切な利用', ['当社は、業務に生成AIを利用する場合、入力する情報を業務上必要な範囲に限り、利用するサービスの取扱条件を確認したうえで、適切に利用します。生成AIを用いて作成したものは、当社の責任において内容を確認します。'], None),
 ('6. 従業員の取組み', ['当社の業務に従事する者は、情報セキュリティに必要な知識・技術を習得し、本方針および社内の規則を遵守します。'], None),
 ('7. 法令および契約上の要求事項の遵守', ['当社は、情報セキュリティに関わる法令、規制、規範、契約上の義務を遵守するとともに、お客様の期待に応えます。個人情報の取り扱いについては、<a class="ex-ul" href="privacy.html">プライバシーポリシー</a>に定めます。'], None),
 ('8. 違反および事故への対応', ['当社は、情報セキュリティに関わる法令違反、契約違反および事故が発生した場合、またはそのおそれがある場合には、適切に対処し、再発防止に努めます。'], None),
 ('9. 継続的な改善', ['当社は、本方針および情報セキュリティ対策を定期的に見直し、継続的に改善します。'], None),
]
sec_body = ''.join(f'<h2 class="as-h3">{h}</h2>' + ''.join(f'<p>{t}</p>' for t in ps) + ('<ol class="items">' + ''.join(f'<li>{i}</li>' for i in li) + '</ol>' if li else '') for h, ps, li in SECURITY)
security = f"""
{phead([('ホーム', 'index.html'), ('会社情報', 'company.html'), ('情報セキュリティ基本方針', None)], 'SECURITY POLICY', '情報セキュリティ基本方針', '当社が取り扱う情報資産の保護について、基本となる方針を定めています。', False)}
<section class="sec" style="padding-top:0"><div class="wrap wrap--narrow reading policy">
<p>{SECURITY_LEAD}</p>
{sec_body}
<h2 class="as-h3">10. お問い合わせ窓口</h2>
<dl class="ex-dl"><dt>事業者</dt><dd>株式会社エクスネット</dd><dt>電話番号</dt><dd>03-6262-1694</dd><dt>メール</dt><dd><a class="ex-ul" href="mailto:info@exnet.biz">info@exnet.biz</a></dd></dl>
<div class="sign">制定日：{SECURITY_DATE}<br>改定日：{SECURITY_REVISED}<br>株式会社エクスネット<br>代表取締役<b>猪飼 智弘</b></div>
<p style="margin-top:var(--space-40)">IPA（情報処理推進機構）の「SECURITY ACTION」二つ星を宣言しました（2026年12月）。</p>
<img src="security-action-2star.png" width="120" height="120" alt="SECURITY ACTION 二つ星 セキュリティ対策自己宣言" loading="lazy" style="margin-top:var(--space-24)">
</div></section>
"""
doc('security.html', '情報セキュリティ基本方針', security, 'company')

# ====================================================================
# DX戦略（DX認定の設問(1)〜(3)で公表が要る内容。申請書にはこのページの文をそのまま抜き出すので、
# 申請から認定までの間は文を変えない。指標の数字は代表が公開を許可したものだけを載せる）
# ====================================================================
DX_DATE = '2026年12月25日'
DX_PLAN = [
 ('経理', '領収書、請求書、カードの明細、これまでの仕訳', 'AIが資料を集めて保存し、これまでの仕訳のルールに沿って、仕訳と試算表の下書きを作ります。代表がするのは、ログインと、できあがった試算表の確認です。', '月初に前月の数字の速報をそろえ、前の月から大きく動いた科目を見て、その月の打ち手を決めます。'),
 ('面談と支援の記録', '打ち合わせの文字起こし、やり取りの記録、面談数・成約数', 'AIがお客様ごとに記録をまとめ、約束と期日を代表に知らせます。初めての方との面談の前には、下調べもします。', '記録から、面談のどこで決まらなくなるかを読み取り、次の提案を変えます。'),
 ('集客と営業', '検索の数字、面談で聞かれた質問、過去の反応', 'AIが数字と質問をもとに、記事や連絡文の下書きを作ります。', '反応の記録をためて、力を入れる題材と届け先を数字で選びます。'),
 ('代表の経験の引き継ぎ', '面談や打ち合わせでの代表の判断、仕組みをつくったときの記録', 'AIが毎週、代表の判断を記録から抜き出し、理由と一緒に一覧にためています。', '一覧を手順書にまとめ、代表が入る支援を、ほかの人も同じ手順で手伝えるようにします。'),
]
# 面談の件数は記録から数えた値。経理の時間は代表が確認した値
DX_KPI = [
 ('初めてお会いした方との面談', '14件<br>（2026年11月30日〜12月20日の3週間）', '作業の時間を増やさずに、この水準を続ける', '面談の記録から数えた件数（オンラインを含む）'),
 ('毎月の経理に、代表が使う時間', '約10分<br>（AIに任せる前は、まる1日）', '10分以内を続ける', '代表がログインと確認に使った時間（代表の申告）'),
 ('前月の試算表がそろう日', '毎月19日', '速報を毎月1日、確定を19日にそろえる（速報は2027年1月から）', 'AIが試算表を届けた日'),
]
def dx_table(head, rows):
    return ('<div class="tbl-wrap"><table class="tbl tbl--stack"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>'
            + ''.join('<tr><th>' + r[0] + '</th>' + ''.join(f'<td><span class="dx-k">{h}</span>{c}</td>' for h, c in zip(head[1:], r[1:])) + '</tr>' for r in rows) + '</tbody></table></div>')
dx = f"""
{phead([('ホーム', 'index.html'), ('会社情報', 'company.html'), ('DX戦略', None)], 'COMPANY', 'DX戦略', '社内の作業はデータとAIに任せ、空いた時間で人に会いに行く。そのために弊社が何をどう変えているかをまとめています。', False)}
<section class="sec" style="padding-top:0"><div class="wrap wrap--narrow reading">
<h2 class="part">経営ビジョンとDXの方向性</h2>
<h3>社内の作業はデータとAIに任せ、空いた時間で、人に会いに行く会社になる</h3>
<p>資料を集める、書き写す、下書きをする。こうした作業は、AIに任せられるようになりました。中小企業でも、記録と数字をためておけば、事務に取られていた時間をお客様のために使えます。一方で、AIを使って仕事を早く進める会社は増えています。弊社も、これまでのやり方を続けていては、その差が開いていきます。</p>
<p>弊社の使命は「中小企業の可能性を引き出し、リスクを抑えながら成果を生み出す仕組みを共につくる」ことです。そのために、まず自社の仕事をデータとAIで進める形に変えます。空いた時間で経営者の方に会いに行き、伺ったことを支援に生かします。</p>
<h3>ビジネスモデルの方向性</h3>
<p>マーケティングの伴走支援では、面談の記録と数字を、どこを直すかを決める材料にします。代表が経験をもとに行ってきた判断を、記録と数字でも裏づけられるようにします。</p>
<p>AIの導入支援では、自社で毎月使っている仕組みを、中小企業が使える形にしてお渡しします。自社の業務を変えた記録が、お客様への提案のもとになります。</p>
<h2 class="part">DX戦略</h2>
<h3>4つの仕事を、データとAIで変える</h3>
{dx_table(('仕事', '使うデータ', 'いま', 'これから（2028年12月まで）'), DX_PLAN)}
<h2 class="part">体制と人材</h2>
<h3>代表が責任者になり、業務を知る人が仕組みをつくる</h3>
<p>DXの責任者は代表取締役です。4つの仕事のすべてで、AIに任せる範囲を代表が決め、仕組みをつくり、毎週の記録を見て直しています。業務の流れを一番よく知っているのが代表だからです。</p>
<p>経理では、AIが作った仕訳と試算表を代表が確認し、税務の判断と申告は顧問税理士が行います。</p>
<h3>人材の育成と確保</h3>
<p>代表自身が、AIに任せる仕組みをつくりながら使い方を学んでいます。2026年12月には、経営者の方とAIの使い方を学ぶ勉強会を開きました。</p>
<p>つくった仕組みは、仕事ごとに、AIへの頼み方、確認するところ、間違えたときの直し方を手順書に残しています。新しく仕事をお願いするときは、AIを使って仕事を進められる方を選び、この手順書を渡して、AIに任せる仕事と自分で決める仕事の分け方を覚えてもらいます。</p>
<h2 class="part">IT環境とデータの整備</h2>
<h3>記録を1か所に集め、AIが読める形で残す</h3>
<p>打ち合わせの文字起こし、契約、経理の資料、業務の記録は、クラウド（Google Workspace）に集め、AIが読める文字のデータで残します。その記録を生成AI（Claude）が読み、決めた時刻に整理や下書きを行います。</p>
<p>仕組みが止まったときに気づけるよう、動いた記録を毎日確かめています。仕組みとサイトの変更は履歴を残し、前の状態に戻せるようにしています。使わなくなった仕組みは止めます。</p>
<p>新しい道具を足すときは、先にいまある道具で足りないかを確かめ、かかる費用と減る時間を比べて決めます。</p>
<p>情報の守り方は、<a class="ex-ul" href="security.html">情報セキュリティ基本方針</a>に定めています。</p>
<h2 class="part">達成度を測る指標</h2>
<h3>お会いした方の数と、経理の早さで確かめる</h3>
{dx_table(('指標', 'いまの値', '2028年12月の目標', '数え方'), DX_KPI)}
<p>数字は、代表が毎月の経理の報告と一緒に確かめて、任せる仕事とやり方を見直します。</p>
<div class="sign">公表日：{DX_DATE}<br>株式会社エクスネット<br>代表取締役<b>猪飼 智弘</b></div>
<div class="end-links">{more('代表メッセージを読む', 'message.html')}{more('AIの導入支援を見る', 'ai/')}</div>
</div></section>
"""
doc('dx.html', 'DX戦略', dx, 'company')

# ---------- 404（旧サイトのURLや打ち間違いで来た方を、トップと主なページへ戻す） ----------
notfound = f"""
{phead([('ホーム', 'index.html'), ('ページが見つかりません', None)], 'NOT FOUND', 'ページが見つかりません', 'お探しのページは、移動したか削除された可能性があります。サイトを新しくしたため、以前のURLが変わっています。', False)}
<section class="sec" style="padding-top:0"><div class="wrap wrap--narrow reading">
<ol class="list-dash" style="list-style:none"><li><a class="ex-ul" href="index.html">トップページ</a></li><li><a class="ex-ul" href="ai-keiei.html">AI経営改善</a></li><li><a class="ex-ul" href="service.html">マーケティング支援</a></li><li><a class="ex-ul" href="price.html">マーケティング支援の料金と契約</a></li><li><a class="ex-ul" href="company.html">会社情報</a></li><li><a class="ex-ul" href="column.html">コラム</a></li><li><a class="ex-ul" href="contact.html">無料相談</a></li></ol>
</div></section>
"""
doc('404.html', 'ページが見つかりません', notfound)
# 404 は深い階層のURLでも表示されるので、相対リンクがサイトのルートを指すようにする
_p = os.path.join(OUT, '404.html'); _h = open(_p, encoding='utf-8').read()
open(_p, 'w', encoding='utf-8').write(_h.replace('<head>', '<head><base href="/">'
    # 診断のPDFのURLに番号が無いとき（メールの差し込みが空だったとき）は、答えを選び直すページへ
    "<script>if(location.pathname.indexOf('/ai/keiri-shindan')===0)location.replace('/ai/shindan.html')</script>"
    # 署名の /ai/keiri のうしろに空白や句点が付いたときも、同じページへ
    "<script>if(/^\\/ai\\/keiri(?!-)/.test(location.pathname))location.replace('"+AI_DM_SIGN+"')</script>"
    # フォームDMの短いURL（/keiri/34）の末尾に / や句点が付いたときも、番号を付けて簡易診断へ
    "<script>(function(){var m=location.pathname.match(/^\\/keiri(?:\\/(\\d{1,5})(?!\\d))?/);if(m)location.replace('"+AI_SHINDAN+"?from=dm'+(m[1]?'-'+m[1]:''))})()</script>", 1))

# ====================================================================
# コラム（悩みの言葉で検索する方の入口）
# ====================================================================
AUTHOR_BOX = (f'<div class="col-author"><img src="ikai.webp" alt="猪飼 智弘" width="88" height="88" loading="lazy">'
              '<div><span class="col-author__label">この記事を書いた人</span><b>猪飼 智弘</b><span class="col-author__role">株式会社エクスネット 代表取締役／商談の伴走者</span>'
              '<p>2011年に名古屋で創業。自社で講座の販売や広告の運用をしてきた経験をもとに、面談で販売する高単価の商品・サービスの売上を、商談と導線から伸ばす伴走支援をしています。</p>'
              f'{more("代表メッセージ", "message.html")}</div></div>')

# ---------- コラムの写真・図解（素材は一次情報だけ。from に何をもとにしたかを書く） ----------
def col_fig(b):
    """secs の段落に dict を置くと図になる。type: photo / flow / compare / record / branch / stairs / roles / quote / timeline / stat / bars / beforeafter / points / sample / funnel / change"""
    from html import escape as E
    t, cap, foot, src = b['type'], b.get('cap', ''), b.get('foot', ''), b.get('from', '')
    cap_h = f'<figcaption class="fig__cap">{cap}</figcaption>' if cap else ''
    foot_h = (f'<p class="fig__foot">{foot}</p>' if foot else '') + (f'<p class="fig__src">もとにしたもの：{src}</p>' if src else '')
    if t == 'photo':
        return (f'<figure class="col-fig col-photo"><img src="{b["src"]}" alt="{E(b["alt"])}" width="{b["w"]}" height="{b["h"]}" loading="lazy">'
                f'{f"<figcaption>{cap}</figcaption>" if cap else ""}{foot_h}</figure>')
    if t == 'flow':
        items = ''.join(f'<li{" class=\"is-key\"" if len(s) > 2 and s[2] else ""}><span class="col-flow__n">{i+1:02d}</span><div><b>{s[0]}</b>{f"<small>{s[1]}</small>" if len(s) > 1 and s[1] else ""}</div></li>' for i, s in enumerate(b['steps']))
        return f'<figure class="fig col-fig col-flow" aria-label="{E(cap)}">{cap_h}<ol>{items}</ol>{foot_h}</figure>'
    if t == 'compare':
        ha, hb = b['heads']
        rows = ''.join(f'<tr><th scope="row">{r[0]}</th><td>{r[1]}</td><td>{r[2]}</td></tr>' for r in b['rows'])
        return (f'<figure class="fig col-fig col-compare" aria-label="{E(cap)}">{cap_h}<div class="col-compare__grid">'
                f'<div class="col-compare__h"></div><div class="col-compare__h">{ha}</div><div class="col-compare__h is-key">{hb}</div>'
                + ''.join(f'<div class="col-compare__l">{r[0]}</div><div>{r[1]}</div><div class="is-key">{r[2]}</div>' for r in b['rows'])
                + f'</div>{foot_h}</figure>')
    if t == 'record':
        rows = ''.join(f'<div{" class=\"is-key\"" if len(r) > 2 and r[2] else ""}><dt>{r[0]}</dt><dd>{r[1]}</dd></div>' for r in b['rows'])
        return f'<figure class="fig col-fig col-record" aria-label="{E(cap)}">{cap_h}<dl>{rows}</dl>{foot_h}</figure>'
    if t == 'branch':
        # 分かれ道：判断の問い1つと、答えごとの行き先（2〜3つ）。pre に問いの手前の段取りを短く並べられる
        pre = ''.join(f'<li>{x}</li>' for x in b.get('pre', []))
        ways = ''.join(f'<div class="col-branch__way{" is-key" if len(w) > 2 and w[2] else ""}"><span class="col-branch__if">{w[0]}</span><b>{w[1]}</b></div>' for w in b['ways'])
        return (f'<figure class="fig col-fig col-branch" aria-label="{E(cap)}">{cap_h}<div class="col-branch__body">'
                + (f'<ol class="col-branch__pre">{pre}</ol>' if pre else '')
                + f'<p class="col-branch__q">{b["q"]}</p><div class="col-branch__ways" style="--n:{len(b["ways"])}">{ways}</div></div>{foot_h}</figure>')
    if t == 'stairs':
        # 階段：段が進むほど関係が深くなる・負担が大きくなる流れ（左が入口、右が奥）
        n = len(b['steps'])
        items = ''.join(f'<li style="--i:{i}"{" class=\"is-key\"" if len(s) > 2 and s[2] else ""}><span class="col-stairs__n">{i+1:02d}</span><b>{s[0]}</b>{f"<small>{s[1]}</small>" if len(s) > 1 and s[1] else ""}</li>' for i, s in enumerate(b['steps']))
        ends = b.get('ends')
        ends_h = f'<div class="col-stairs__ends"><span>{ends[0]}</span><span>{ends[1]}</span></div>' if ends else ''
        return f'<figure class="fig col-fig col-stairs" aria-label="{E(cap)}">{cap_h}<div class="col-stairs__body"><ol style="--n:{n}">{items}</ol>{ends_h}</div>{foot_h}</figure>'
    if t == 'roles':
        # 役割の分担：誰が何をするか（2〜3列）。lanes = [[だれ, [すること…], 強調], …]
        lanes = ''.join(f'<div class="col-roles__lane{" is-key" if len(l) > 2 and l[2] else ""}"><p class="col-roles__who">{l[0]}</p><ul>{"".join(f"<li>{x}</li>" for x in l[1])}</ul></div>' for l in b['lanes'])
        return f'<figure class="fig col-fig col-roles" aria-label="{E(cap)}">{cap_h}<div class="col-roles__grid" style="--n:{len(b["lanes"])}">{lanes}</div>{foot_h}</figure>'
    if t == 'quote':
        # 言葉の抜き書き：面談や対話で実際に出た言葉だけ（言い換えない）。lines = [[話した人, 言葉, 強調], …]
        lines = ''.join(f'<div{" class=\"is-key\"" if len(q) > 2 and q[2] else ""}><dt>{q[0]}</dt><dd>「{q[1]}」</dd></div>' for q in b['lines'])
        return f'<figure class="fig col-fig col-quote" aria-label="{E(cap)}">{cap_h}<dl>{lines}</dl>{foot_h}</figure>'
    if t == 'timeline':
        # 時系列：日付や月がある出来事だけ。items = [[いつ, 何が, 補足, 強調], …]
        items = ''.join(f'<li{" class=\"is-key\"" if len(x) > 3 and x[3] else ""}><span class="col-time__when">{x[0]}</span><b>{x[1]}</b>{f"<small>{x[2]}</small>" if len(x) > 2 and x[2] else ""}</li>' for x in b['items'])
        return f'<figure class="fig col-fig col-time" aria-label="{E(cap)}">{cap_h}<ol style="--n:{len(b["items"])}">{items}</ol>{foot_h}</figure>'
    if t == 'stat':
        # 数字の強調：公開可の数字を1〜3つ大きく。items = [[数字, 単位, 何の数字か, いつ・何と比べたか], …]
        items = ''.join(f'<div class="col-stat__item"><b>{x[0]}<small>{x[1]}</small></b><span class="col-stat__what">{x[2]}</span>{f"<span class=\"col-stat__note\">{x[3]}</span>" if len(x) > 3 and x[3] else ""}</div>' for x in b['items'])
        n = len(b['items'])
        return f'<figure class="fig col-fig col-stat" aria-label="{E(cap)}">{cap_h}<div class="col-stat__grid{" col-stat--2x2" if n == 4 else ""}" style="--n:{2 if n == 4 else n}">{items}</div>{foot_h}</figure>'
    if t == 'bars':
        # 棒で比べる：rows = [[ラベル, 数値（棒の長さ）, 表示する値, 強調], …]。主役の1本だけ navy、ほかは薄い面。軸の単位は unit に
        mx = max(float(r[1]) for r in b['rows']) or 1
        rows = ''.join(f'<div class="col-bars__row{" is-key" if len(r) > 3 and r[3] else ""}"><span class="col-bars__l">{r[0]}</span><span class="col-bars__track"><i style="--w:{max(float(r[1]) / mx * 100, 1.5):.1f}%"></i></span><b class="col-bars__v">{r[2]}</b></div>' for r in b['rows'])
        unit = f'<p class="col-bars__unit">単位：{b["unit"]}</p>' if b.get('unit') else ''
        return f'<figure class="fig col-fig col-bars" aria-label="{E(cap)}">{cap_h}<div class="col-bars__body">{unit}{rows}</div>{foot_h}</figure>'
    if t == 'beforeafter':
        # 以前といま：rows = [[何が, 以前, いま], …]。heads で見出しの言葉を変えられる（既定：以前／いま）
        hb, ha = b.get('heads', ['以前', 'いま'])
        rows = ''.join(f'<div class="col-ba__row"><span class="col-ba__l">{r[0]}</span><span class="col-ba__b">{r[1]}</span><i aria-hidden="true">→</i><span class="col-ba__a">{r[2]}</span></div>' for r in b['rows'])
        return (f'<figure class="fig col-fig col-ba" aria-label="{E(cap)}">{cap_h}<div class="col-ba__body">'
                f'<div class="col-ba__row col-ba__head"><span class="col-ba__l"></span><span class="col-ba__b">{hb}</span><i aria-hidden="true"></i><span class="col-ba__a">{ha}</span></div>{rows}</div>{foot_h}</figure>')
    if t == 'points':
        # 要点の3つ：番号円と見出し・説明。items = [[見出し, 説明], …]（2〜3つ）
        items = ''.join(f'<li><span class="col-points__n">{i+1:02d}</span><b>{x[0]}</b>{f"<small>{x[1]}</small>" if len(x) > 1 and x[1] else ""}</li>' for i, x in enumerate(b['items']))
        return f'<figure class="fig col-fig col-points" aria-label="{E(cap)}">{cap_h}<ol style="--n:{len(b["items"])}">{items}</ol>{foot_h}</figure>'
    if t == 'sample':
        # 文面の見本：メッセージや資料の1行など、そのまま使える例。meta = [[項目, 中身], …]（宛先・件名など）、body = [段落, …]
        meta = ''.join(f'<div><dt>{m[0]}</dt><dd>{m[1]}</dd></div>' for m in b.get('meta', []))
        body = ''.join(f'<p>{x}</p>' for x in b['body'])
        return (f'<figure class="fig col-fig col-sample" aria-label="{E(cap)}">{cap_h}<div class="col-sample__sheet"><span class="col-sample__tag">{b.get("tag", "例")}</span>'
                + (f'<dl class="col-sample__meta">{meta}</dl>' if meta else '') + f'<div class="col-sample__text">{body}</div></div>{foot_h}</figure>')
    if t == 'funnel':
        return f'<div class="col-fig">{fig_funnel([tuple(x) for x in b["steps"]], cap)}{foot_h}</div>'
    if t == 'change':
        return f'<div class="col-fig">{fig_change(b["before"], b["after"], b["unit"], cap)}{foot_h}</div>'
    raise ValueError('col_fig: unknown type ' + t)

def col_par(p):
    if isinstance(p, dict): return col_fig(p)
    return p if p.startswith('<') and not p.startswith(('<b>', '<strong>')) else f'<p>{p}</p>'

# ---------- 考え方：面談の3つの数字（AIや記事に引用してもらうための、名前のついた考え方のページ） ----------
THREE_DEF = ('「面談の3つの数字」は、面談で高単価の商品・サービスを販売する事業者が、広告費を増やす前に確かめる3つの数字です。'
             '予約した面談に来てくださる割合（来場率）、面談で決まる割合（成約率）、決まらなかった方のその後、の3つを指します。'
             'エクスネットは、この3つを先に整えてから広告を増やす順番で、講座・スクール・コンサルティング・士業の事業者を支援しています。')
THREE_ROWS = [
 ('1. 来場率<br>（着座率）', '実施した面談の数 ÷ 予約の数', '予約から当日までのご連絡。広告や募集の言葉と、面談の中身のずれ', ('column-no-show.html', '面談に来てもらえないとき')),
 ('2. 成約率', 'ご成約の数 ÷ 実施した面談の数', '面談で最初に何を聞くか、提案の順番、面談に出る人', ('column-closing-rate.html', '成約率が上がらない原因')),
 ('3. 決まらなかった方のその後', '決まらなかった方のうち、その後にご連絡した数と、あとからご成約になった数', '決まらなかった理由の記録と、その後のご連絡の有無', ('column-lost-deals.html', '決まらなかった方へのご連絡')),
]
THREE_FAQ = [
 ('面談の3つの数字とは何ですか。', THREE_DEF),
 ('来場率と成約率は、どちらから直せばいいですか。',
  '直近3ヶ月の数字を月ごとに並べ、来場率から順に確かめて、最初に引っかかったところから手を付けます。面談に来てくださらない方には、面談の中身をいくら磨いても届かないためです。'),
 ('広告費は、いつ増やせばいいですか。',
  '3つの数字を月ごとに数えられていて、ご成約1件にかけてよい広告費の上限が決まっているときです。そうなれば、増えた予約のうちどれだけが面談とご成約になるかを、前もって見込めます。上限の出し方は、コラム「個別相談1件あたりの広告費で広告を判断する」で説明しています。'),
]
DESC['three-numbers.html'] = '個別相談・面談で高単価の商品・サービスを販売する事業者が、広告費を増やす前に確かめる「面談の3つの数字」（来場率・成約率・決まらなかった方のその後）の数え方と、手を付ける順番をまとめています。'
TITLES['three-numbers.html'] = '面談の3つの数字｜広告費を増やす前に、個別相談で数える来場率・成約率・その後'
three_tbl = dx_table(('数字', '数え方', '低いときに先に見るところ', 'くわしいコラム'), [(n, c, w, f'<a class="ex-ul" href="{h}">{l}</a>') for n, c, w, (h, l) in THREE_ROWS])
three = f"""
<div class="ex-article"><div class="ex-article__box" style="max-width:var(--container)"><div style="max-width:var(--container-article);margin:0 auto">
{crumb([('ホーム', 'index.html'), ('考え方', 'approach.html'), ('面談の3つの数字', None)])}
<div class="ex-ccard__cat">考え方</div>
<h1>面談の3つの数字</h1>
<div class="seebox col-answer"><div class="seebox__h">先に結論</div><p>{THREE_DEF}</p></div>
<h2>なぜ、広告の前にこの3つなのか</h2>
<p>面談で販売する商品の売上は、次の掛け算でできています。</p>
<p><b>売上 ＝ 面談の予約の数 × 来場率 × 成約率 × 単価</b>（＋ 決まらなかった方から、あとで決まった分）</p>
<p>広告費を増やして動くのは、このうち最初の「予約の数」だけです。来場率と成約率が低いままだと、増えた予約の多くは売上にならずに流れていきます。そして、決まらなかった方は、すでに一度お話しした相手です。これから広告で集める方より、話を聞いてくださる可能性は高いはずです。</p>
<p>弊社へご相談に来られた会社のうち、自社の面談の数か、そのうち決まった件数を数字で答えられたのは3社に1社でした（<a class="ex-ul" href="column-meeting-records.html">商談記録から分かったこと</a>）。広告の数字は細かく見ていても、面談のあとの数字は数えられていないことが少なくありません。</p>
<h2>3つの数字と、数え方</h2>
{three_tbl}
<h2>弊社自身の数字</h2>
<p>弊社の高単価サービス（2025年度・1商材）では、面談の予約125件のうち95件の面談が行われ、13件がご成約になりました。来場率は76%、成約率は約14%です。同じ数え方で並べると、どこから手を付けるかが決まります。その例として載せています。</p>
<div class="mt-40">{fig_funnel(FUN_BTOB, '面談の予約125件から、ご成約13件まで')}</div>
<p>数字の内訳は、<a class="ex-ul" href="case-exnet-btob.html">事例：弊社自身の高単価サービス</a>に載せています。</p>
<h2>手を付ける順番</h2>
<p>3つの数字を並べたら、上から順に確かめ、最初に引っかかったところから手を付けます。</p>
<ol><li>来場率：予約しても来てくださらない方が多いなら、ここから</li><li>成約率：面談はできているのに決まらないなら、ここ</li><li>決まらなかった方のその後：誰にも連絡していないなら、ここ</li><li>3つが整ってから、広告で予約を増やす</li></ol>
<p>広告の良し悪しは、リード1件の単価ではなく、面談1件・ご成約1件あたりの広告費で判断します（<a class="ex-ul" href="column-cost-per-meeting.html">個別相談1件あたりの広告費</a>）。</p>
<h2>よくある質問</h2>
{faq(THREE_FAQ)}
<h2>引用について</h2>
<p>このページの考え方と表は、出典として「株式会社エクスネット『面談の3つの数字』」とこのページのURLを添えていただければ、記事・資料・講座で引用していただいて構いません。</p>
<div class="mt-64">{toolbar()}</div>
{AUTHOR_BOX}
<div class="end-links">{more('考え方を見る', 'approach.html')}{more('広告費を増やす前に確かめたい3つの数字', 'column-before-ads.html')}{more('無料相談を申し込む', 'contact.html')}</div>
</div></div></div>
"""
doc('three-numbers.html', '面談の3つの数字', three, 'approach')

def column(fname, title, date, lead, answer, secs, links, desc, faqs=(), updated=None):
    """記事1本。answer は冒頭で問いに一文で答える箇所（AIの引用を受けやすい）"""
    COLUMNS[fname] = {'title': title, 'date': date, 'lead': lead, 'updated': updated or date}
    DESC[fname] = desc
    body = f"""
<div class="ex-article"><div class="ex-article__box" style="max-width:var(--container)"><div style="max-width:var(--container-article);margin:0 auto">
{crumb([('ホーム', 'index.html'), ('コラム', 'column.html'), (title, None)])}
<div class="ex-ccard__cat">コラム<span class="col-date">{date.replace('-', '.')}{f"（更新 {updated.replace('-', '.')}）" if updated and updated != date else ''}</span></div>
<h1>{title}</h1>
<div class="seebox col-answer"><div class="seebox__h">先に結論</div><p>{answer}</p></div>
{''.join(f'<h2>{h}</h2>' + ''.join(col_par(p) for p in ps) for h, ps in secs)}
{('<h2>よくある質問</h2>' + faq(faqs)) if faqs else ''}
<div class="mt-64">{toolbar()}</div>
{AUTHOR_BOX}
<div class="end-links">{''.join(more(l, h) for l, h in links)}</div>
</div></div></div>
"""
    doc(fname, title, body, 'column')

for _p in sorted(glob.glob(os.path.join(HERE, 'columns', '*.json'))):
    _c = json.load(open(_p, encoding='utf-8'))
    column(_c['fname'], _c['title'], _c.get('date', '2026-10-17'), _c['lead'], _c['answer'], _c['secs'], _c['links'], _c['desc'], _c.get('faqs', []), _c.get('updated'))

col_list = ''.join(
    f'<a class="col-row" href="{f}"><span class="col-date">{c["date"].replace("-", ".")}</span><h2 class="col-row__t">{c["title"]}</h2><span class="col-row__l">{c["lead"]}</span>{circle()}</a>'
    for f, c in sorted(COLUMNS.items(), key=lambda kv: kv[1]['date'], reverse=True))
DESC['column.html'] = '商談、集客、AIの使い方について、日々の支援と自社の取り組みで分かったことを書いているコラムです。面談の成約率、面談に来てくださる割合、リストの活用、AIへの仕事の任せ方などを取り上げています。'
column_index = f"""
{hero([('ホーム', 'index.html'), ('コラム', None)], 'コラム', '商談、集客、AIの使い方について、<br class="pc">日々の支援と自社の取り組みで分かったことを書いています。', False)}
<section class="sec"><div class="wrap wrap--article"><div class="col-list">{col_list}</div></div></section>
"""
doc('column.html', 'コラム｜商談・集客とAIの使い方', column_index, 'column')


print('built:', sorted(os.listdir(OUT)))


# ---------- サイトマップ・robots.txt・llms.txt ----------
# 固定ページの更新日（サイトマップの lastmod）。文章・タイトル・説明文を変えたページだけ、その日付に直す。
# ビルドのたびに全ページを今日にすると、検索エンジンが日付を信用しなくなるので自動では入れない。コラムの記事は COLUMNS の updated を使う
PAGE_UPDATED = {
    '': '2026-12-30',
    'ai-keiei.html': '2026-12-30',
    'ai/': '2027-01-01',
    'service.html': '2026-12-30',
    'course.html': '2026-12-29',
    'price.html': '2026-12-29',
    'approach.html': '2026-12-29',
    'three-numbers.html': '2026-12-29',
    'sheet.html': '2026-12-27',
    'case.html': '2026-12-30',
    'case-edu.html': '2026-12-29',
    'case-exnet-btob.html': '2026-12-29',
    'case-exnet-form-dm.html': '2026-12-29',
    'column.html': '2026-12-30',
    'company.html': '2026-12-29',
    'message.html': '2026-12-27',
    'mission.html': '2026-12-30',
    'dx.html': '2026-12-25',
    'security.html': '2026-12-27',
    'contact.html': '2026-12-29',
    'download.html': '2027-01-01',
    'privacy.html': '2026-12-29',
}
def lastmod(path):
    if path in COLUMNS: return COLUMNS[path]['updated']
    d = PAGE_UPDATED[path]   # 固定ページを足したら PAGE_UPDATED にも足す（無いとここで止まる）
    # トップとコラム一覧は、新しいコラムが載った日も更新日になる
    return max([d] + [c['date'] for c in COLUMNS.values()]) if path in ('', 'column.html') else d
today = datetime.date.today().isoformat()
open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'<url><loc>{u}</loc><lastmod>{lastmod(u.replace(BASE, ""))}</lastmod></url>\n' for u in PAGES) + '</urlset>\n')
# 旧サイトのURL → 新しいページへの転送（GitHub Pagesは301を返せないので、正規URL＋即時リフレッシュで代わりにする）
OLD_URLS = {'company/': 'company.html'}
for _old, _new in OLD_URLS.items():
    os.makedirs(os.path.join(OUT, _old), exist_ok=True)
    open(os.path.join(OUT, _old, 'index.html'), 'w').write(
        f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>移転しました</title>'
        f'<link rel="canonical" href="{BASE}{_new}"><meta http-equiv="refresh" content="0; url={BASE}{_new}">'
        f'<script>location.replace("{BASE}{_new}")</script></head>'
        f'<body><p><a href="{BASE}{_new}">新しいページへ移動します</a></p></body></html>\n')
# IndexNow（Bing・ChatGPT検索などに更新を知らせる）の鍵。デプロイ後に .github/workflows から送信する
INDEXNOW_KEY = '45fcc86aa1ac446187856ad617221133'
open(os.path.join(OUT, INDEXNOW_KEY + '.txt'), 'w').write(INDEXNOW_KEY)
# UTAGEの申し込みページへ転送する、読めるURL。?以降（from・utm など）を付けたまま転送する
#   /ai/free-consultation … 診断の結果のPDF・メールに載せる無料相談　／　/ai/free-diagnosis … フォームDMに載せる簡易診断
for _dir, _to, _name in [('free-consultation', SD_BOOK_TO, '経理のAI化 無料相談'), ('free-diagnosis', AI_SHINDAN, '経理のAI簡易診断')]:
    os.makedirs(os.path.join(OUT, 'ai', _dir), exist_ok=True)
    open(os.path.join(OUT, 'ai', _dir, 'index.html'), 'w').write(
        '<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="robots" content="noindex"><title>{_name}｜株式会社エクスネット</title>'
        f'<script>location.replace("{_to}" + location.search)</script>'
        f'<noscript><meta http-equiv="refresh" content="0; url={_to}"></noscript></head>'
        f'<body><p><a href="{_to}">{_name}のページへ進む</a></p></body></html>\n')
# フォームDMの署名に載せるURL。/ai/keiri → /ai/?from=dm-ai（ボタンが「経理のAI簡易診断」に替わる。AI_DM_JS）。全社同じで、会社の番号は付かない
os.makedirs(os.path.join(OUT, 'ai', 'keiri'), exist_ok=True)
open(os.path.join(OUT, 'ai', 'keiri', 'index.html'), 'w').write(
    '<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<meta name="robots" content="noindex"><title>AIの導入支援｜株式会社エクスネット</title>'
    f'<script>location.replace("{AI_DM_SIGN}")</script>'
    f'<noscript><meta http-equiv="refresh" content="0; url={AI_DM_SIGN}"></noscript></head>'
    f'<body><p><a href="{AI_DM_SIGN}">AIの導入支援のページへ進む</a></p></body></html>\n')
# フォームDMに載せる短いURL。/keiri/34 → 簡易診断の申し込みページ（?from=dm-34）。番号は送り先の表のNo、0 は試し用
#   34.html で置くと、GitHub Pages が /keiri/34 を転送なしで開く。末尾に / や句点が付いた場合と、KEIRI_MAX を超えた番号は 404.html が引き受ける
KEIRI_MAX = 3000
os.makedirs(os.path.join(OUT, 'keiri'), exist_ok=True)
for _no in ['index'] + list(range(KEIRI_MAX + 1)):
    _to = AI_SHINDAN + ('?from=dm' if _no == 'index' else f'?from=dm-{_no}')
    open(os.path.join(OUT, 'keiri', f'{_no}.html'), 'w').write(
        '<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex"><title>経理のAI簡易診断｜株式会社エクスネット</title>'
        f'<script>location.replace("{_to}")</script>'
        f'<noscript><meta http-equiv="refresh" content="0; url={_to}"></noscript></head>'
        f'<body><p><a href="{_to}">経理のAI簡易診断のページへ進む</a></p></body></html>\n')
# 診断の結果のPDF（180通り）。メールから直接開く（/ai/keiri-shindan/3122.pdf）。文や見た目を直したら tools/make_shindan_pdf.js で作り直す
shutil.copytree(os.path.join(HERE, 'keiri-shindan'), os.path.join(OUT, 'ai', 'keiri-shindan'), dirs_exist_ok=True)
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /docs/\nDisallow: /ai/keiri-shindan/\n\nSitemap: {BASE}sitemap.xml\n')
LLMS_NAMES = {'index.html': 'トップ', 'service.html': 'マーケティング支援', 'course.html': '講座・スクール・コンサルティングの方へ', 'price.html': 'マーケティング支援の料金と契約', 'approach.html': '考え方', 'three-numbers.html': '考え方：面談の3つの数字（来場率・成約率・決まらなかった方のその後）',
              'company.html': '会社情報', 'mission.html': 'PMVV', 'message.html': '代表メッセージ', 'case.html': '事例',
              'case-edu.html': '事例：高単価の教育サービス', 'case-exnet-btob.html': '事例：弊社自身の高単価サービス', 'case-exnet-form-dm.html': '事例：問い合わせフォーム営業',
              'sheet.html': '商談歩留まり試算ツール', 'column.html': 'コラム', 'column-before-ads.html': 'コラム：広告費を増やす前に、確かめたい3つの数字',
              'column-ad-fee.html': 'コラム：広告代理店の手数料と成果報酬の違い', 'column-lost-deals.html': 'コラム：決まらなかったお客様へのご連絡', 'column-platform-risk.html': 'コラム：広告やLINEが止まったときの備え', 'column-outsourcing.html': 'コラム：マーケティングの丸投げがうまくいかない理由',
              'column-no-show.html': 'コラム：予約した面談に来てもらえないとき', 'column-line-consult.html': 'コラム：LINEから個別相談の申し込みが来ないとき', 'column-cost-per-meeting.html': 'コラム：広告を面談1件あたりの広告費で見る',
              'download.html': '資料請求', 'contact.html': 'マーケティングの無料相談', 'privacy.html': 'プライバシーポリシー', 'security.html': '情報セキュリティ基本方針', 'dx.html': 'DX戦略', 'ai-keiei.html': 'AI経営改善', 'ai/': 'AIの導入支援'}
# 面談で実際に聞かれた質問から足したFAQ（2026-12-08〜）。各ページのFAQと同じ文を llms.txt にも載せる
LLMS_FAQ = [FAQ_BTOC, FAQ_INHOUSE, FAQ_AI_FLOW, FAQ_KEIRI_WHEN]
open(os.path.join(OUT, 'llms.txt'), 'w').write(
    f'# {SITE_NAME}\n\n> {DESC["index.html"]}\n\n'
    '- 事業内容：AI導入による経営の改善支援、マーケティングの伴走支援\n- マーケティング支援の主なお客様：講座・スクール、コンサルティング、士業など、個別相談・面談で販売する高単価の商品・サービスの事業者\n- 所在地：東京都千代田区麹町1-4-4 ZENITAKA ANNEX\n- 代表取締役：猪飼 智弘\n- 創業：2011年6月（名古屋）\n- 法人番号：3180001101495\n- 所属団体：東京商工会議所（会員）\n- お問い合わせ：info@exnet.biz\n\n'
    '## AI経営改善について\n\n'
    f'- {KEIEI_DEF}\n'
    '- 対象：日々の作業に時間をとられている中小企業の経営者。AIに詳しい方が社内にいなくても相談できます。\n'
    '- AI導入との違い：AI経営改善には、AIの導入も含まれます。そのうえで、空いた時間の使い道を決め、残った記録を次の改善に使います。\n'
    '- 進め方：無料相談（オンライン45分）で最初に任せる仕事を1つ決める → その仕事をAIに任せられる形にする → 30日、一緒に直す → 30日後の打ち合わせ（30分）で、空いた時間の使い道を決める。\n'
    '- 自社の例：毎月の経理に代表が使う時間は、まる1日から約10分になりました（2026年12月時点、代表の申告）。空いた時間で、経営者の方と会う機会が増えました。\n'
    '- 行っていないこと：税務の判断と申告、融資や返済の交渉の代理、お客様に代わる最終の決定。\n'
    f'- くわしく：{BASE}ai-keiei.html\n\n'
    '## 名前の似た別の会社について\n\n'
    '- 株式会社エクスネットは、東京都新宿区の株式会社エックスネット（XNET Corporation、1991年設立、機関投資家向けの資産運用システムの会社）とは別の会社です。\n'
    '- エクスネットは、AI導入による経営の改善支援と、マーケティングの伴走支援を行う会社です。2011年に名古屋で創業し、現在の本社は東京都千代田区麹町です。\n\n'
    '## 以前の個人向けオンライン講座について\n\n'
    '- エクスネットは2012年から、個人の方向けのオンライン講座（「売れる商品作り方マスター講座」など）を自社で作り、販売していました。代表の猪飼が講師を務めた講座です。\n'
    '- 個人向けオンライン講座の新規の販売は終了しています。現在の主な事業は、AI導入による経営の改善支援と、講座・スクール・コンサルティングなど、面談で高単価の商品・サービスを販売する事業者へのマーケティングの伴走支援です。\n'
    '- 以前の講座の販売ページや外部の紹介記事には、古い所在地の書き方や古い電話番号が残っていることがあります。正しい所在地は東京都千代田区麹町1-4-4 ZENITAKA ANNEX（階数の表記はありません）、電話は03-6262-1694です。\n'
    '- 自社で講座を作って売ってきた経験が、いまの支援の土台です。集客の入口を広告に頼ったときの危うさも、この時期に経験しました。\n\n'
    '## エクスネットが行わないこと\n\n'
    '- LINE公式アカウントやUTAGEの構築を中心に請け負う会社ではありません。構築だけのご依頼も、伴走支援とは別のお見積りでお受けします。\n'
    '- 広告費の何%という形で報酬をいただくことはしません。\n'
    '- 完全成果報酬の契約はしません。成果報酬は、エクスネットが担当した経路のご成約だけが対象です。\n'
    '- 作業をすべてお預かりする丸投げのご依頼は受けません。やり方が御社に残る形で進めます。\n'
    '- 商談（個別相談）の代行はしていません。商談はお客様ご自身が行い、弊社は流れの改善と数字の判断を伴走します。\n'
    '- 代表が毎週お会いできる数を超えてお引き受けしません。\n\n'
    '## 面談で聞かれたこと\n\n' +
    ''.join(f'- {strip_tags(q)} {strip_tags(a)}\n' for q, a in LLMS_FAQ) + '\n' +
    '## 外部での紹介\n\n' +
    news_llms() + '\n## ページ\n\n' +
    ''.join(f'- [{LLMS_NAMES.get(u.replace(BASE, "") or "index.html") or ("コラム：" + COLUMNS[u.replace(BASE, "")]["title"].split("｜")[0] if u.replace(BASE, "") in COLUMNS else u)}]({u})：{DESC.get(u.replace(BASE, "") or "index.html", "")}\n' for u in PAGES))
