// 数字は cars/*/engineering_check.json、言葉は cars/*/CONCEPT.md と ENGINEERING.md から
export const CARS = {
  kagari86: {
    name: 'KAGARI 86', model: 'Opus 5.6', color: '#c02338', size: 1,
    ja: {
      where: '夜の山道', idea: '前輪は曲げるだけ、後輪は押すだけ。暗闇では、手と腰で路面を読む。',
      spec: [['44.8 : 55.2', '', '前後の重さの割合'], ['1157', 'kg', '乗員2人を含む重さ'], ['2.4', 'L', '自然吸気エンジン']],
      why: [['霧で、自分の灯りがまぶしい', '主灯4つを車体の前の籠に吊る。高さは地上450mm。運転者の目から約2.5m前に離す。'], ['曲がりの奥が見えない', '踏み足すと内へ向く後輪駆動。見通し38mの曲がりで、四輪駆動との差は計算で約2%。'], ['車の端がどこか分からない', '前フェンダーの峰をボンネットより高くして、金色の線を通す。運転席から左右とも見える。'], ['暗い車内で手が探す', '手で触る物を金色にそろえる。変速レバー、サイドブレーキ、ドアの引き手、主スイッチ。']]
    },
    en: {
      where: 'Mountain roads at night', idea: 'The front wheels only steer, the rear wheels only push. In the dark, the driver reads the road by hand and hip.',
      spec: [['44.8 : 55.2', '', 'front / rear weight'], ['1157', 'kg', 'with two people aboard'], ['2.4', 'L', 'naturally aspirated']],
      why: [['Your own lights blind you in fog', 'Four main lamps hang in a basket ahead of the nose, 450 mm above the ground and about 2.5 m in front of the driver’s eyes.'], ['You cannot see round the bend', 'Rear drive turns the car inwards when you add throttle. With 38 m of visibility, the calculated gap to four-wheel drive is about 2%.'], ['You cannot tell where the car ends', 'The front fender crests rise above the hood and carry a gold line. The driver sees both.'], ['Hands search in a dark cabin', 'Everything you grab is gold: shift lever, handbrake, door pulls, master switch.']]
    }
  },
  hitokobu41: {
    name: 'HITOKOBU DR41', model: 'Sonnet 5.6', color: '#dfca1c', size: 1.15,
    ja: {
      where: '何日も走る砂漠', idea: '4輪で掻き、鼻を軽く短くして頂上の先を見て、重い物は前後の車軸の間に抱えて帰る。',
      spec: [['44.3 : 55.7', '', '前後の重さの割合'], ['2236', 'kg', '満タン、2人乗り'], ['338', 'mm', '地面とのすき間']],
      why: [['砂丘の頂上の先が見えない', 'エンジンを座席の後ろへ。鼻は短く低くして、先端の高さは約880mm。'], ['補給が少ない', '燃料280Lを重心の近くに置く。予備タイヤ2本は鼻とコブに入れる。'], ['砂で止まると出られない', '四輪駆動。中央の差動は前40：後60で、直結もできる。'], ['壊れたら自分で直す', '前後左右の腕、ダンパー、駆動軸を同じ寸法にして、部品を使い回せるようにする。']]
    },
    en: {
      where: 'Days across the desert', idea: 'Dig with all four wheels, keep the nose short and light to see past the crest, and carry the heavy things home between the axles.',
      spec: [['44.3 : 55.7', '', 'front / rear weight'], ['2236', 'kg', 'full tank, two people'], ['338', 'mm', 'ground clearance']],
      why: [['You cannot see past the dune crest', 'The engine moves behind the seats. The nose stays short and low, about 880 mm at the tip.'], ['Supplies are far apart', '280 L of fuel sits close to the centre of gravity. Two spare tyres go in the nose and the hump.'], ['Stop in sand and you stay there', 'Four-wheel drive with a 40:60 centre differential that can be locked.'], ['You repair it yourself', 'Arms, dampers and drive shafts share the same dimensions on all four corners.']]
    }
  },
  kirisame13: {
    name: 'KIRISAME 13', model: 'GLM 5.4', color: '#7a45c9', size: 1.02,
    ja: {
      where: '雨の林道', idea: '狭く低い体で木の間と枝の下を抜け、泥と水より上に灯火と吸気を置き、滑る路面は4輪で支える。',
      spec: [['56.6 : 43.4', '', '前後の重さの割合'], ['1572', 'kg', '満タン、2人乗り'], ['250', 'mm', '地面とのすき間']],
      why: [['路面が滑る', '四輪駆動。エンジンは横向きにして、前輪の真上に載せる。'], ['水しぶきで吸気がぬれる', '吸気口を左の柱に沿って、高さ1200〜1280mmまで上げる。'], ['低い枝が当たる', '屋根の高さを1365mmに抑える。灯火を入れても1397mm。'], ['石やわだちが床に当たる', '推進軸と排気は床の下の2本のトンネルへ。駆動系の一番低い所は252mm。']]
    },
    en: {
      where: 'Forest tracks in the rain', idea: 'Slip between trees and under branches with a narrow, low body, keep lights and intake above mud and water, and hold a slippery road with four wheels.',
      spec: [['56.6 : 43.4', '', 'front / rear weight'], ['1572', 'kg', 'full tank, two people'], ['250', 'mm', 'ground clearance']],
      why: [['The surface is slippery', 'Four-wheel drive, with the engine mounted sideways directly above the front wheels.'], ['Spray reaches the intake', 'The snorkel climbs the left pillar to between 1200 and 1280 mm.'], ['Low branches hit the roof', 'The roof stays at 1365 mm, or 1397 mm with the lamps.'], ['Stones and ruts hit the floor', 'Prop shaft and exhaust run in two shallow tunnels. The lowest drivetrain point is 252 mm.']]
    }
  }
};
export const T = {
  ja: {
    title: 'AIが設計したラリーカー3台を、部品から組み立てる', skip: '途中の版へ進む', code: 'コードを見る', other: 'English', parts: '部品', play: '組み立てる', pause: '止める',
    modes: { out: '外観', ray: '駆動系', boom: '分解', seat: '運転席' }, loading: '部品を運び込んでいます', failed: '3Dモデルを読み込めませんでした。ページを再読み込みしてください。', picked: '部品名：',
    canvas: '3Dの車。ドラッグで回転、クリックで部品名を表示', cars: '車を選ぶ', modesL: '見せ方を選ぶ', scrub: '組み立ての進み具合', revScrub: '途中の版を選ぶ',
    revH: '最初の形から、完成まで', revP: 'AIが保存するたびに残した、その時点の車です。つまみを動かすと、形が決まるまでの順番をたどれます。', rev: (n, p) => `${n}版目　${p}部品`,
    whyH: '困りごとが、形を決めた', filmH: 'メイキング動画', filmP: '同じ記録をBlenderで描き直した、約2分の映像です。曲と効果音が入っています。',
    makeH: 'この車を、手元で作る', makeP: 'CadQueryのコードから全部品を作り直して、STEPとGLBを書き出します。', src: 'この車の設計コードと記録を読む',
    foot: '架空の車です。数字は仮定を置いた設計計算で、実車での検証はしていません。',
    how: '動画の作り方を見る'
  },
  en: {
    title: 'Three AI-designed rally cars, assembled part by part', skip: 'Skip to revisions', code: 'View code', other: '日本語', parts: 'parts', play: 'Assemble', pause: 'Pause',
    modes: { out: 'Exterior', ray: 'Drivetrain', boom: 'Exploded', seat: 'Driver’s seat' }, loading: 'Bringing in the parts', failed: 'The 3D model did not load. Please reload the page.', picked: 'Part: ',
    canvas: '3D car. Drag to rotate, click to show a part name', cars: 'Choose a car', modesL: 'Choose a view', scrub: 'Assembly progress', revScrub: 'Choose a revision',
    revH: 'From the first shape to the finished car', revP: 'Each image is the car as the AI saved it at that moment. Move the slider to follow how the shape was decided. Notes are in the original Japanese.', rev: (n, p) => `Revision ${n}, ${p} parts`,
    whyH: 'Problems decided the shape', filmH: 'Making film', filmP: 'About two minutes, re-rendered in Blender from the same design records, with music and sound. Captions are in Japanese.',
    makeH: 'Build this car yourself', makeP: 'The CadQuery code rebuilds every part and writes STEP and GLB files.', src: 'Read this car’s design code and records',
    foot: 'These cars are fictional. The figures are design calculations based on assumptions and have not been tested on a real vehicle.',
    how: 'How the films were made'
  }
};
