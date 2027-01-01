"""Does the gate really hold?   python3 .claude/skills/video-team/tests/test_gate.py"""
import json, os, sys, tempfile, unittest
from unittest import mock
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bin'))
import team, post
SEEN = 'I looked at this at all three sizes and it was clear.'

class Gate(unittest.TestCase):
    def setUp(s):
        s.tmp = tempfile.TemporaryDirectory(); s.addCleanup(s.tmp.cleanup); s.d = s.tmp.name + '/test'; os.makedirs(s.d + '/reviews'); p = mock.patch.object(team, 'PLACE', s.tmp.name); p.start(); s.addCleanup(p.stop); s.full = {}
        full = lambda kind: lambda p: {x['id']: (s.full.get(x['id'], 1.), 'measured') for x in team.rubric(kind)['measured']}
        for k in team.KINDS: p = mock.patch.object(team, 'measure_' + k, full(k)); p.start(); s.addCleanup(p.stop)
        s.about(); open(s.d + '/film.mp4', 'wb').write(b'film'); open(s.d + '/thumbnail.jpg', 'wb').write(b'picture'); s.rights([dict(what='voice', licence='own recording', may_earn_money=True)]); s.sent = []
        for who in ('video-reviewer#1', 'video-reviewer#2'): s.review('video', who)
        for who in ('thumbnail-reviewer#1', 'thumbnail-reviewer#2'): s.review('thumbnail', who)
        s.boss()
    def about(s, **k): team.save(s.d + '/production.json', dict(dict(title='What If ONE SECOND Lasted 10 Years for You?', video='film.mp4', thumbnail='thumbnail.jpg', description='You asked for one second. ' * 5, tags=['what if'], chapters=[['0:00', 'The leaf']], earns_money=True), **k))
    def rights(s, used): team.save(s.d + '/rights.json', dict(used=used))
    def review(s, kind, who, score=10, change={}, veto={}, seen=SEEN, fix='Make the letters larger'):
        R = team.rubric(kind); team.save(f"{s.d}/reviews/{kind}-{who.replace('#', '-')}.json", dict(kind=kind, reviewer=who, mark=team.Production('test').mark(kind), scores={q['id']: dict(score=change.get(q['id'], score), seen=seen, fix=fix) for q in R['judged']}, veto={v['id']: dict(found=v['id'] in veto, why='seen at 1:20') for v in R['veto']}))
    def boss(s, decision='go'): team.save(s.d + '/reviews/supervisor.json', dict(decision=decision, why=['because'], marks={k: team.Production('test').mark(k) for k in team.KINDS}))
    def gate(s): return team.gate('test')
    def stopped(s, text): v = s.gate(); s.assertFalse(v['pass_']); s.assertIn(text, ' | '.join(v['stop'])); return v

    def test_perfect_passes(s): v = s.gate(); s.assertTrue(v['pass_'], v['stop']); s.assertEqual(v['scores'], dict(video=100., thumbnail=100.))
    def test_95_passes_and_a_hair_less_does_not(s):
        for a, ok in ((10 - 5 / 1.5, True), (10 - 5.01 / 1.5, False)):   # "question" is worth 15 points
            s.review('thumbnail', 'thumbnail-reviewer#1', change=dict(question=a)); v = s.gate(); s.assertEqual(v['pass_'], ok, v['scores'])
        s.assertEqual(v['scores']['thumbnail'], 94.9)   # never rounded up
    def test_each_of_the_two_must_reach_95(s): s.review('video', 'video-reviewer#1', change=dict(hook=5)); s.stopped('video: 94.0 points'); s.review('video', 'video-reviewer#1'); s.boss(); s.review('thumbnail', 'thumbnail-reviewer#2', score=9); s.stopped('thumbnail: 92.5 points')
    def test_the_lower_review_counts(s): s.review('video', 'video-reviewer#1', change=dict(story=4)); s.review('video', 'video-reviewer#2', change=dict(hook=4)); s.assertAlmostEqual(s.gate()['parts'][0]['total'], 100 - 7.2 - 7.2)
    def test_measured_points_count(s): s.full['loudness'] = 0.; s.full['cuts'] = .5; s.stopped('video: 93.0 points')
    def test_one_reviewer_is_not_enough(s): os.remove(s.d + '/reviews/video-video-reviewer-2.json'); s.stopped('1 of 2 independent')
    def test_the_same_reviewer_twice_is_one(s): f = s.d + '/reviews/video-video-reviewer-2.json'; r = json.load(open(f)); r['reviewer'] = 'video-reviewer#1'; team.save(f, r); s.stopped('1 of 2 independent')
    def test_makers_cannot_review(s): s.review('thumbnail', 'thumbnail-maker'); s.stopped('a maker cannot review')
    def test_a_number_without_a_reason_does_not_count(s): s.review('video', 'video-reviewer#1', seen='good'); s.stopped('does not say what was seen')
    def test_under_10_needs_a_way_to_fix_it(s): s.review('video', 'video-reviewer#1', score=9.9, fix=''); s.stopped('no way to fix it')
    def test_scores_over_10_or_true_are_refused(s):
        for x in (11, True, '10', None): s.review('video', 'video-reviewer#1', change=dict(hook=x)); s.stopped('no score from 0 to 10')
    def test_a_changed_film_needs_new_reviews(s): open(s.d + '/film.mp4', 'ab').write(b'.'); s.stopped('0 of 2 independent reviews of exactly this file (2 are about an earlier version)')
    def test_a_changed_thumbnail_needs_new_reviews(s): open(s.d + '/thumbnail.jpg', 'ab').write(b'.'); s.stopped('thumbnail: 0 of 2')
    def test_a_changed_title_needs_new_reviews(s): s.about(title='What If You Could Fly for 10 Years?'); s.stopped('video: 0 of 2')
    def test_a_veto_stops_100_points(s): s.review('video', 'video-reviewer#1', veto={'facts'}); s.boss(); s.stopped('veto by video-reviewer#1, facts')
    def test_unanswered_veto(s): f = s.d + '/reviews/video-video-reviewer-1.json'; r = json.load(open(f)); r['veto']['rights']['found'] = None; team.save(f, r); s.stopped('not answered')
    def test_the_supervisor_must_say_go(s): os.remove(s.d + '/reviews/supervisor.json'); s.stopped('supervisor: no "go"'); s.boss('stop'); s.stopped('supervisor: stopped it')
    def test_the_supervisor_cannot_lift_a_score(s): s.review('video', 'video-reviewer#1', score=9); s.boss('go'); s.stopped('94.0 points')
    def test_a_go_for_an_earlier_version_is_no_go(s): open(s.d + '/thumbnail.jpg', 'ab').write(b'.'); [s.review('thumbnail', f'thumbnail-reviewer#{i}') for i in (1, 2)]; s.stopped('supervisor: no "go" for exactly these files')
    def test_the_bar_cannot_be_lowered_in_the_rubric(s):
        real = team.rubric
        with mock.patch.object(team, 'rubric', lambda k: dict(real(k), need=50)): s.review('video', 'video-reviewer#1', score=9); s.stopped('95 are needed')
    def test_licences(s):
        s.rights([]); s.stopped('rights.json does not say'); s.rights([dict(what='storyteller', licence='free plan', may_earn_money=False)]); s.stopped('not cleared for a channel that earns money'); s.rights([dict(what='storyteller', licence='free plan', may_earn_money=False, credit='elevenlabs.io')]); s.about(earns_money=False); s.stopped('the description must name: elevenlabs.io')
        s.about(earns_money=False, description='You asked for one second. ' * 5 + 'Voices: elevenlabs.io'); s.assertTrue(s.gate()['pass_'])
    def test_a_form_needs_sheets_of_this_file(s):
        s.assertRaises(team.Stop, team.main, ['form', 'test', 'video', 'video-reviewer#3']); team.save(s.d + '/.sheets-video.json', team.Production('test').mark('video')); team.main(['form', 'test', 'video', 'video-reviewer#3']); s.stopped('no score from 0 to 10'); open(s.d + '/film.mp4', 'ab').write(b'.'); s.assertRaises(team.Stop, team.main, ['form', 'test', 'video', 'video-reviewer#4'])
    def test_missing_files(s): os.remove(s.d + '/film.mp4'); s.stopped('the video is missing')
    def test_names_cannot_leave_the_folder(s): s.assertRaises(team.Stop, team.Production, '../test')

    # ---- posting
    def google(s, thumb=200, refuse=0):
        size = os.path.getsize(s.d + '/film.mp4')
        def ask(url, data=None, headers={}, method=None):
            s.sent.append((url, method)); 
            if url == post.TOKEN: return 200, {}, b'{"access_token": "test"}'
            if 'upload/youtube/v3/videos' in url: s.meta = json.loads(data); return 200, {'Location': 'https://up'}, b''
            if url == 'https://up': return 200, {}, b'{"id": "abc"}'
            if 'thumbnails/set' in url: return thumb, {}, b'{}'
            return 200, {}, json.dumps(dict(items=[dict(status=s.meta['status'])])).encode()
        for q in (mock.patch.object(post, 'ask', ask), mock.patch.object(post.team, 'load', lambda f, d=None, real=team.load: dict(client_id='a', client_secret='b', refresh_token='c') if f == post.LOGIN else real(f, d))): q.start(); s.addCleanup(q.stop)
    def test_nothing_is_sent_when_the_gate_stops(s):
        s.google(); s.review('thumbnail', 'thumbnail-reviewer#1', score=9)
        for f in (post.send, post.pack): s.assertRaises(team.Stop, f, 'test')
        s.assertEqual(s.sent, []); s.assertFalse(os.path.exists(s.d + '/pack')); s.assertFalse(os.path.exists(s.d + '/posted.json'))
    def test_a_written_verdict_is_not_believed(s): s.google(); s.review('video', 'video-reviewer#1', score=9); team.save(s.d + '/verdict.json', dict(pass_=True, scores={}, parts=[], stop=[])); s.assertRaises(team.Stop, post.send, 'test'); s.assertEqual(s.sent, [])
    def test_sending(s):
        s.google(); post.send('test'); s.assertEqual(s.meta['status']['privacyStatus'], 'private'); s.assertEqual(s.meta['snippet']['title'], 'What If ONE SECOND Lasted 10 Years for You?'); s.assertIn('0:00 The leaf', s.meta['snippet']['description']); s.assertEqual(team.load(s.d + '/posted.json')['link'], 'https://youtu.be/abc'); s.assertRaises(team.Stop, post.send, 'test')   # not twice
    def test_public_only_when_asked(s): s.google(); post.send('test', 'public'); s.assertEqual(s.meta['status']['privacyStatus'], 'public')
    def test_at_a_time(s): s.google(); s.assertRaises(team.Stop, post.send, 'test', at='tomorrow'); post.send('test', at='2027-01-05T17:00:00Z'); s.assertEqual((s.meta['status']['privacyStatus'], s.meta['status']['publishAt']), ('private', '2027-01-05T17:00:00Z'))
    def test_no_thumbnail_no_public_film(s): s.google(thumb=403); post.send('test', 'public'); s.assertIn((post.API + '/youtube/v3/videos?part=status', 'PUT'), s.sent); s.assertIn('THUMBNAIL NOT SET', team.load(s.d + '/posted.json')['notes'][0])
    def test_pack(s): post.pack('test'); s.assertEqual(sorted(os.listdir(s.d + '/pack')), ['description.txt', 'film.mp4', 'tags.txt', 'thumbnail.jpg', 'title.txt'])

    # ---- ideas
    def test_ideas(s):
        f = s.tmp.name + '/ideas.json'; j = {q['id']: 9 for q in team.rubric('idea')['judged']}; team.save(f, [dict(title='What If You Found Some Money?', scores=dict(j)), dict(title='What If You Secretly Trained Inside a Volcano for 10 Years?', scores=dict(j))]); o = team.ideas(f); s.assertIn('Volcano', o[0]['title']); s.assertTrue(o[0]['make_it']); s.assertFalse(o[1]['make_it']); team.save(f, [dict(title='What If?', scores={})]); s.assertRaises(team.Stop, team.ideas, f)
    # ---- the pictures the critics look at
    def test_times_on_the_sheets(s):   # a film that gets lighter every second: the picture itself tells when it was taken
        f = s.tmp.name + '/grey.mp4'; team.run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', "color=black:s=192x108:r=10:d=31,format=gray,geq=lum='16+T*5'", '-g', '20', f)
        team.sheet_video(mock.Mock(file=lambda k: f, dir=s.tmp.name), None); from PIL import Image; im = Image.open(s.tmp.name + '/sheets/sheet00.jpg').convert('L'); first = im.getpixel((200, 120))
        for k in range(10): s.assertAlmostEqual((im.getpixel((k % 5 * 384 + 200, k // 5 * 216 + 120)) - first) * 219 / 255 / 5, 3 * k, delta=.45)
if __name__ == '__main__': unittest.main(buffer=True)
