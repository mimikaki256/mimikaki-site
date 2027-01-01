"""2027-01-01 新記事：イーサリアム・ビットコイン積立の結果（FREDの価格で計算）。公開後は再実行しない。"""
import sys, json
sys.path.insert(0, 'tools')
from helpers import *
ME = json.load(open('/home/user/work/crypto_me_20261230.json'))   # [月末, 1銘柄に入れた額, BTC, ETH, S&P500（2万円分）]
d, paid, btc, eth, sp = ME[-1]
assert d == '2026-12-30' and len(ME) == 71
man = lambda v: round(v / 1e4)
assert (man(paid), man(btc), man(eth), man(btc + eth), man(sp)) == (71, 100, 62, 162, 246)
assert round((btc/paid-1)*100) == 41 and round((eth/paid-1)*100) == -13
assert round(((btc+eth)/(2*paid)-1)*100) == 14 and round((sp/(2*paid)-1)*100) == 74
assert sum(x[3] < x[1] for x in ME) == 19

GREEN, RED, BLUE, GOLD, GRAY = '#0d6b58', '#b0463c', '#2e78aa', '#8a6a12', '#8a98a3'

def chart():
    W, H, L, R, T, B = 364, 300, 52, 90, 12, 30
    mx = 200e4
    x = lambda i: L + (W - L - R) * i / (len(ME) - 1)
    y = lambda v: T + (H - T - B) * (1 - v / mx)
    s = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="毎月1万円ずつ積み立てたビットコインとイーサリアムの評価額の推移" style="width:100%;height:auto;display:block;font-family:Meiryo,sans-serif">'
    for v in (0, 50, 100, 150, 200):
        s += f'<line x1="{L}" x2="{W-R}" y1="{y(v*1e4):.1f}" y2="{y(v*1e4):.1f}" stroke="#e3ebe7"/><text x="{L-8}" y="{y(v*1e4)+6:.1f}" font-size="15" text-anchor="end" fill="#40564c">{v}万</text>'
    for i, r in enumerate(ME):
        if r[0][5:7] == '12' and r[0][:4] in ('2021', '2023', '2025'):
            s += f'<text x="{x(i):.1f}" y="{H-8}" font-size="15" text-anchor="middle" fill="#40564c">{r[0][2:4]}年末</text>'
    def line(k, c, w, dash=''):
        pts = ' '.join(f'{x(i):.1f},{y(r[k]):.1f}' for i, r in enumerate(ME))
        return f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}"{dash} stroke-linejoin="round"/>'
    s += line(1, GRAY, 1.8, ' stroke-dasharray="6 5"') + line(3, RED, 2.2) + line(2, GREEN, 2.2)
    for v, c, t, dy in ((btc, GREEN, 'BTC100万', 2), (paid, GRAY, '元本71万', 2), (eth, RED, 'ETH62万', 19)):
        s += f'<circle cx="{x(70):.1f}" cy="{y(v):.1f}" r="4.5" fill="{c}"/><text x="{x(70)+7:.1f}" y="{y(v)+dy:.1f}" font-size="15" font-weight="700" fill="{"#5b6b78" if c==GRAY else c}">{t}</text>'
    return s + '</svg>'

b = ''
b += P('「イーサリアムの積立って、続けたら儲かるの？」。値上がりの予想ではなく、<strong>実際の価格で「毎月1万円を5年11か月」続けた結果</strong>を計算しました。投資夫婦も、2021年2月から毎月2万円（ビットコインとイーサリアム）を積み立てています。')
b += BOX('この記事の結論', ['月1万円×71か月で、<strong>イーサリアムは71万円→62万円（−13％）</strong>。',
                       'ビットコインは<strong>71万円→100万円（＋41％）</strong>。',
                       '同じ2万円をS&amp;P500に積み立てた場合（＋74％）には届かない。少額で持つ。'])
b += TALK('wife', '6年近く積み立てても、イーサリアムは元本割れなの？')
b += TALK('husband', '2026年12月30日の価格で計算するとそうなるんだ。ただ、同じ積立でも、2025年9月末なら2倍を超えていたよ。')

b += H2('イーサリアムとビットコインの積立｜71か月の結果')
b += P('2021年2月1日から2026年12月30日まで、それぞれ月1万円を毎日に分けて買った場合です。')
b += f'<div style="border:1px solid #d8e2dd;border-radius:12px;background:#fff;padding:16px;margin:18px 0"><div style="font-weight:700;font-size:17px;margin-bottom:10px">毎月1万円ずつ積み立てた評価額（月末）</div>{chart()}<div style="font-size:15px;color:#555;margin-top:8px">緑＝ビットコイン、赤＝イーサリアム、点線＝入れたお金。売買の手数料・スプレッド・税金は入れていません。</div></div>\n'
b += TILES('2026年12月30日の結果（それぞれ71万円を入れた場合）', [
    ('イーサリアム', '約62万', '−13％（約−9万円）'),
    ('ビットコイン', '約100万', '＋41％（約＋29万円）'),
    ('2つの合計', '約162万', '142万円を入れて＋14％')])
b += P('同じ期間、同じ金額でも、<strong>どちらを選んだかで約38万円の差</strong>がつきました。')

b += H2('途中はどうだった？−50％から＋122％まで動いた')
b += P('最後の数字だけでは、続ける大変さは見えません。月末ごとの損益を並べると、こうなります。')
b += COMPARE('積立の損益がいちばん悪かった月・よかった月（始めて半年以降の月末）', [
    ('ビットコイン', '2022年12月末 −46％／2025年9月末 ＋236％', '2026年12月30日は＋41％'),
    ('イーサリアム', '2022年6月末 −50％／2024年5月末 ＋122％', '2026年12月30日は−13％')])
b += P('イーサリアムは、71回の月末のうち<strong>19回が元本割れ</strong>でした。4回に1回を少し超える割合です。')
b += TALK('wife', '−50％のときにやめていたら、どうなっていたの？')
b += TALK('husband', 'イーサリアムは17万円が約8.6万円になった時点で確定だね。続けた場合は、そのあと元本の2倍を超えた時期があった。でも今はまた元本割れ。続ければ必ず戻る、とも言えないんだ。')

b += H2('始めた年で結果はどう変わる？2024年以降はどちらもマイナス')
b += P('各年の1月（2021年だけ2月）に月1万円で始め、2026年12月30日まで続けた場合です。')
b += CHECK('始めた年ごとの損益', [
    ('2021年に開始（71万円）', 'BTC ＋41％／ETH −13％'),
    ('2022年に開始（60万円）', 'BTC ＋37％／ETH −14％'),
    ('2023年に開始（48万円）', 'BTC ＋9％／ETH −22％'),
    ('2024年に開始（36万円）', 'BTC −27％／ETH −32％'),
    ('2025年に開始（24万円）', 'BTC −34％／ETH −27％'),
    ('2026年に開始（12万円）', 'BTC −24％／ETH −19％')], tag='結果')
b += P('イーサリアムは、<strong>どの年に始めても元本割れ</strong>です。「長く積み立てれば安心」は、この6年の暗号資産には当てはまりませんでした。')

b += H2('同じ月2万円をS&amp;P500に積み立てていたら？')
b += BARS('月2万円×71か月＝142万円の行き先', [
    ('S&amp;P500だけ', 246, BLUE), ('BTC・ETHを1万円ずつ', 162, GREEN), ('入れたお金', 142, GRAY)], '万円',
    'S&amp;P500は指数を円に直した計算で、配当・信託報酬・税金は入れていません。')
b += P('差は80万円以上です。しかも投資信託ならNISAで税金が0円になりますが、暗号資産の利益は雑所得で、給与と合わせて税金がかかります。')

b += H2('投資夫婦の場合｜残高は約170万円、持つのは資産の約4％')
b += EQ('投資夫婦の暗号資産の積立', [('毎月', '2万円', ''), ('2021年2月から', '71か月', '×')], ('入れたお金', '約142万円'))
b += TILES('実際の残高', [('2025年1月', '約340万', '暴落の前'), ('2025年3月', '約234万', '2か月で−31％'), ('2026年12月末', '約170万', '資産全体の3.91％')])
b += P('残高には貸出申請中の分も含みます。以前はXRP（リップル）も積み立てていたので、上の計算（約162万円）とぴったり同じにはなりません。')
b += P('2025年1〜3月の下落でも、<strong>売らず、積立額も変えていません</strong>。資産の中心はインデックス投資で、暗号資産は少額のサテライト枠です。')
b += TALK('wife', '残高が大きく減っても、家計は困らないの？')
b += TALK('husband', '資産全体の約4％だからね。約4,341万円のうちの約170万円だから、ここから半分になっても、全体では約2％の減りなんだ。')

b += H2('イーサリアムの積立、始める？続ける？')
b += CHECK('あなたはどれ？', [
    ('これから始めたい', '新NISAの積立と生活費の備えが先。そのうえで、半分になっても困らない金額だけ。'),
    ('積み立て中で、元本割れしている', '「資産全体の何％か」を見る。決めた割合の中なら、慌てて売らなくてよい。多すぎるなら積立額を減らす。'),
    ('イーサリアムだけを積み立てている', 'この71か月では、ビットコインと分けたほうが損益の差がならされた。1つに集中していないかを見直す。')], tag='判断')
b += P('暗号資産の損は、給与や株の利益と相殺できません（国税庁）。売るときの税金と手取りの計算ツールは、次の記事にあります。')
b += LC('crypto-btc-eth-beginner-investing')

b += H2('まとめ｜イーサリアム積立は「少額で、割合を決めて」')
b += BOX('今日からできること', ['暗号資産が<strong>資産全体の何％か</strong>を計算する。', '半分になったときの金額を見て、困るなら積立額を下げる。', 'これから増やすお金は、新NISAのインデックス投資を先に。'])
b += f'''<details style="margin:18px 0"><summary>▶ 計算の前提と、参考にした資料（タップで開く）</summary><div style="font-size:15px;line-height:1.85;padding:10px 4px">
<p>価格：{A("https://fred.stlouisfed.org/series/CBBTCUSD","FRED｜Coinbase Bitcoin")}、{A("https://fred.stlouisfed.org/series/CBETHUSD","FRED｜Coinbase Ethereum")}、{A("https://fred.stlouisfed.org/series/SP500","FRED｜S&amp;P500")}、為替は{A("https://fred.stlouisfed.org/series/DEXJPUS","FRED｜ドル円")}（2027年1月1日に確認。12月30日の計算には、公表されている最後の12月24日の為替を使用）。</p>
<p>月1万円をその月の日数で割り、毎日の価格で買った計算です。実際の取引所では売値と買値の差（スプレッド）がかかるので、結果はこれより悪くなります。</p>
<p>税金：{A("https://www.nta.go.jp/publication/pamph/shotoku/kakuteishinkokukankei/kasoutuka/index.htm","国税庁｜暗号資産に関する税務上の取扱い")}。</p></div></details>
'''
b += '<p class="has-small-font-size">※過去の価格での計算で、将来の結果を約束するものではありません。暗号資産は値動きが大きく、元本保証はありません。購入をすすめる記事ではなく、投資の判断はご自身でお願いします。</p>\n'

T = 'イーサリアム積立は儲かる？毎月1万円を5年11か月続けた結果｜ビットコインとの差と投資夫婦の残高'
o = {'id': 2091, 'slug': 'ethereum-bitcoin-tsumitate-results', 'status': 'publish', 'date': '2027-01-01T09:30:00', 'modified': '2027-01-01T09:30:00',
     'title': T, 'seo_title': T, 'head_title': T,
     'description': 'イーサリアムを毎月1万円、2021年2月から71か月積み立てた結果は71万円→約62万円（−13％）、ビットコインは約100万円（＋41％）。始めた年ごとの損益、S&P500との差、月2万円を続ける投資夫婦の実際の残高を公開します。',
     'categories': ['投資の基礎知識'], 'featured': {'src': '/wp-content/uploads/2026/12/ethereum-tsumitate-eyecatch.webp', 'card': '/wp-content/uploads/2026/12/ethereum-tsumitate-eyecatch-768x432.webp', 'w': 1344, 'h': 756, 'alt': 'イーサリアム積立、続けたら儲かる？シーソーにのった金色のコインと紫の結晶を見くらべる夫婦のイラスト'}, 'body': b}
json.dump(o, open('content/posts/ethereum-bitcoin-tsumitate-results.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
import re
print(len(re.sub(r'<svg.*?</svg>|<[^>]+>|\s', '', b, flags=re.S)))
