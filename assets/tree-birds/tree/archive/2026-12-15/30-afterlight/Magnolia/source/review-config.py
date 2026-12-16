"""Chosen proofs from the actual saved Afterlight and its exact parent."""
import json, sys
from pathlib import Path
D=Path(sys.argv[1])
boards=[
 dict(name='The-First-Winter',title='The first winter',sub='Same orchard and lens  /  The first little leaves stay near their stem.',cols=3,w=348,cells=[
  ['renders/First-fall-tree','The first leaves fall'],
  ['baseline/First-winter-tree','Before  /  forkline in winter'],
  ['renders/First-winter-tree','After  /  the same first winter'],
  ['renders/Late-settling','Settled from the first fall'],
  ['renders/Second-day','Year two. Same ground.'],
  ['renders/New-stalk','Old leaves beneath new growth']]),
 dict(name='Leaves-from-Last-Season',title='Leaves from last season',sub='The mature orchard  /  A few exact leaves remain after the crown turns bare.',cols=3,w=348,cells=[
  ['baseline/Mature-rest','The earlier winter floor'],
  ['renders/Mature-rest','The new winter floor'],
  ['renders/Mature-wake','The first day of the next season'],
  ['renders/Mature-bloom-ground','Still there beneath the first flowers'],
  ['renders/Mature-bloom','The same tree in flower'],
  ['renders/Winter-ground','Another winter after another fall']]),
 dict(name="Springs-Leaving",title='The same tree, more than one spring',sub='Young growth to the mature orchard  /  Camera distance follows the size of the tree.',cols=4,w=286,cells=[
  ['renders/Pioneer','First small shoot'],['renders/July','Its first full leaf'],['renders/First-winter-tree','First year at rest'],['renders/Year2','Second summer'],
  ['renders/Mature-bloom','Mature flower before leaf'],['renders/Last-Summer','Full summer crown'],['renders/Last-Autumn','Leaves in flight'],['renders/Last-Winter','Bare wood and resting buds']]),
 dict(name='Afterlight-Profile',title='From small shoot to full crown',sub='Native portrait art  /  A mock profile, not a running app.',cols=5,w=245,portrait=True,
   cells=[['Magnolia-Profile-'+n,t] for n,t in [('First','First shoot'),('Summer','Second summer'),('Bloom','Flowers first'),('Autumn','The fall'),('Winter','Bare and resting')]])
 ]
has_mid=all((D/'renders'/(k+'.png')).is_file() for k in ('Year8','Year16'))
if has_mid:
 entry=next(b for b in boards if b['name']=='Springs-Leaving')
 entry['cols']=5
 entry['w']=244
 entry['cells'][4:4]=[['renders/Year8','Year 8 · the crown spreads'],['renders/Year16','Year 16 · thicker scaffold']]
film=[]
def add(k,t,h,c=None):
 q=dict(image=k,caption=t,hold=h)
 if c:q['cue']=c
 film.append(q)
add('Pioneer','This is the first shoot.',21,'01  /  FIRST GROWTH')
add('July','First leaves, first summer.',26,'02  /  SUMMER')
add('First-fall-tree','The brown leaves let go.',22,'03  /  AUTUMN')
for f in range(1099,1115):
 if (D/'renders'/('Stay-'+str(f)+'.png')).is_file():
  add('Stay-'+str(f),'Where the first leaves land.',2,'03  /  AUTUMN')
add('Late-settling','The leaves settle.',18,'04  /  THE GROUND')
add('First-winter-tree','Winter leaves a trace.',24,'05  /  WINTER')
add('Second-day','Year two. The same ground.',20,'06  /  RENEWAL')
add('New-stalk','New growth above the old leaves.',24,'07  /  SPRING')
add('Year2','The canopy is still learning its shape.',24,'08  /  YOUNG TREE')
if has_mid:
 add('Year8','The young crown grows wider.',20,'08  /  YEAR EIGHT')
 add('Year16','The main branches thicken.',20,'08  /  YEAR SIXTEEN')

add('Mature-rest','The orchard floor remembers.',23,'09  /  MATURE WINTER')
add('Mature-bloom','Blooms return before the leaves.',24,'10  /  MATURE SPRING')
add('Last-Summer','Full summer cloak.',21,'11  /  MATURE SUMMER')
add('Last-Autumn','One more autumn, on the same tree.',22,'12  /  MATURE AUTUMN')
add('Last-Winter','Bare branches. The cycle continues.',26,'13  /  MATURE WINTER')
payload=dict(boards=boards,story=film,portraits=['first','season2','spring','autumn','winter'],matched=['First-winter-tree','Mature-rest'],unaffected_original=json.loads((D/'credited-plates.json').read_text()))
(D/'review-settings.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
