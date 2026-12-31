import json, base64, urllib.request, os, time, sys
from concurrent.futures import ThreadPoolExecutor
KEY="sk-c0428ywk2c40q5py04tiz5z2izygzvqjao08919es0q4auwz"
base=os.path.dirname(os.path.abspath(__file__)); proj=os.path.dirname(base)
outdir=os.path.join(proj,"assets","audio")
items=[
 {"id":"narr_0_intro","style":"轻松活泼、像在课堂上跟同学聊天的语气，语速稍快，带一点神秘感和笑意","text":"先问大家一个问题：如果让你用手机拍一张春天，你会拍什么？是校门口的樱花，是手里的奶茶，还是教室窗外那棵绿得发光的树？八十多年前，有个二十岁的男生，只用了几行字，就拍下了一整个春天。他叫穆旦。今天这节课，我们就跟着他的镜头，一起《我看》。"},
 {"id":"narr_1_author","style":"元气满满、像在给同学安利一位宝藏人物，语速适中，重点词稍微加重","text":"先来认识一下这位大佬。穆旦，原名查良铮，一九一八年生于天津，祖籍浙江海宁。和写武侠的金庸，查良镛，同属海宁查家，是同族兄弟。他十七岁考进清华大学外文系，抗战爆发后随学校南迁，成为西南联大的学生。他是九叶诗派的代表人物，后来还成了翻译界的天花板，把普希金、拜伦、雪莱、济慈都带进了中文世界。写《我看》这年，他只有二十岁。"},
 {"id":"narr_2_scene","style":"生动形象、像在讲电影分镜，节奏明快，有画面感","text":"我们先看前两节。穆旦简直是个天生的摄影师。第一镜，向晚的春风，悄悄揉过丰润的青草。一个揉字，把风写成了温柔的手。第二镜，镜头拉开，远水荡起一片绿潮，草地像潮水一样涌动。第三镜，镜头往上，飞鸟平展着翅翼，静静吸入深远的晴空。一个吸字，写出了天空的深邃。第四镜，流云慢慢红晕，像喝醉了酒，沉醉了凝望它的大地。四组镜头，从草地到远水，从飞鸟到云霞，全都是活的。"},
 {"id":"narr_3_think","style":"娓娓道来、稍微放慢，带一点哲思和沉思感","text":"到了第三节，诗人突然从风景里抬起头，喊了一声：哦，逝去的多少欢乐和忧戚，我枉然在你的心胸里描画！这里的你，指的就是大自然。它包容一切，欢乐也好，忧愁也罢，都能装下。第四节，他想起远古的哲人，那些曾经对着自然赞叹过的前辈，如今只剩下生命的静流，随着季节起伏。热闹是自然的，安静是诗人的。一热一冷，就把诗推向了哲理。"},
 {"id":"narr_4_final","style":"越来越激昂、有感染力，像在朗诵又像在鼓劲，结尾坚定明亮","text":"第五节，全诗的高潮。去吧，去吧，哦生命的飞奔！诗人对着生命喊：去跑，去飞，去坦荡地漫游。鸟的歌唱，云的流盼，树的摇曳，三个比喻排比在一起，像开了三倍速的春天。最后他说：让我的呼吸与自然合流，让欢笑和哀愁都洒向我心里，像季节燃起花朵，又把它吹熄。热烈地开，也坦然地落，这就是穆旦的生命观。"},
 {"id":"narr_5_emotion","style":"清晰有条理、像在梳理知识框架，语速适中，结尾提醒记笔记","text":"所以这首诗的情感，不是一条直线，而像一条过山车。前两节，是欢喜和沉醉；第三节，转为怅惘和追问；第四节，沉静下来，开始哲思；第五节，豁达，激昂，向上。如果用一个词来概括，就是：热爱自然，礼赞生命。有欢乐，也有忧戚；有热烈，也有从容。这里请大家记一下笔记。"},
 {"id":"narr_6_skill","style":"干脆利落、像在划重点，略带俏皮，语速稍快","text":"再来盘点一下考点。意象有：春风、青草、远水、绿潮、飞鸟、晴空、流云、大地、天风和花朵。手法上，揉、低首、红晕、沉醉，是拟人；绿潮和生命的静流，是比喻；飞鸟的动和晴空的静，是动静结合；鸟的歌唱、云的流盼、树的摇曳，是排比。还有反复出现的呼告：去吧，去吧，哦！把感情直接喊出来。这些，都是答题时的加分项。"},
 {"id":"narr_7_bg","style":"语气变得沉稳深情，讲故事的语调，语速放慢，结尾有力而温暖","text":"可是你知道吗？写出这么明亮的诗的人，当时刚刚走完一段特别难的路。一九三七年抗战全面爆发，北京大学、清华大学、南开大学被迫南迁。一九三八年二月，两百多名师生组成湘黔滇步行团，从长沙走到昆明，三千五百华里，走了六十八天。二十岁的穆旦，就在队伍里。到了云南蒙自，他在南湖边读书、写诗，写下了《我看》。后来一九四二年，他又参加中国远征军，去了缅甸战场，九死一生。所以诗里的忧戚和哀愁，不是矫情，是一个青年对家国的牵挂。他走过的路那么苦，写下的诗却那么亮。"},
 {"id":"narr_8_summary","style":"活泼温暖、像下课前跟同学们聊天，最后一句充满力量","text":"最后总结一下。这首诗，看的是景，动的是情，想的是理，喊出的是生命的志。景、情、理、志，四步走。下课之前，给大家布置三个小任务：第一，今天放学，抬头看三十秒天空；第二，用我看开头，写三行属于你的诗；第三，如果最近有点 emo，就把烦恼交给风。去吧，去吧，像穆旦写的那样，让我们的呼吸与自然合流。谢谢大家！"},
 {"id":"poem_recite","style":"饱含深情地朗诵现代诗，语速舒缓，有停顿和呼吸感，声音明亮而克制，结尾昂扬","text":"我看。穆旦。我看一阵向晚的春风，悄悄揉过丰润的青草，我看它们低首又低首，也许远水荡起了一片绿潮；我看飞鸟平展着翅翼，静静吸入深远的晴空里，我看流云慢慢地红晕，无意沉醉了凝望它的大地。哦，逝去的多少欢乐和忧戚，我枉然在你的心胸里描画！哦！多少年来你丰润的生命，永在寂静的谐奏里勃发。也许远古的哲人怀着热望，曾向你舒出咏赞的叹息，如今却只见他生命的静流，随着季节的起伏而飘逸。去吧，去吧，哦生命的飞奔，叫天风挽你坦荡地漫游，像鸟的歌唱，云的流盼，树的摇曳；哦，让我的呼吸与自然合流！让欢笑和哀愁洒向我心里，像季节燃起花朵又把它吹熄。"}
]
lock={}
import threading
_print_lock=threading.Lock()
def log(*a):
    with _print_lock: print(time.strftime("%H:%M:%S"),*a,flush=True)
def synth(it):
    out=os.path.join(outdir,it["id"]+".wav")
    if os.path.exists(out) and os.path.getsize(out)>20000:
        log("SKIP",it["id"]); return
    body={"model":"mimo-v2.5-tts","messages":[{"role":"user","content":it["style"]},{"role":"assistant","content":it["text"]}],"audio":{"format":"wav","voice":"茉莉"}}
    for attempt in range(4):
        t=time.time()
        try:
            req=urllib.request.Request("https://api.xiaomimimo.com/v1/chat/completions",data=json.dumps(body).encode(),headers={"api-key":KEY,"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=300) as r:
                res=json.loads(r.read().decode())
            data=res["choices"][0]["message"]["audio"]["data"]
            b=base64.b64decode(data)
            if len(b)<10000: raise Exception("too small %d"%len(b))
            open(out,"wb").write(b)
            log("OK",it["id"],len(b),"bytes","%.1fs"%(time.time()-t)); return
        except Exception as e:
            log("ERR",it["id"],attempt,repr(e)[:200]); time.sleep(8*(attempt+1))
    log("FAILED",it["id"])
with ThreadPoolExecutor(max_workers=2) as ex:
    list(ex.map(synth,items))
log("ALL DONE")
