"""Refresh the cost worksheet from the fixed comparison basket, not live quotes.
All figures in CNY per fitted piece; pricing evidence 2026-12-14, UTC+08.
"""
from design import *
from decimal import Decimal as D
import csv
from collections import Counter
T='淘宝标题索引，未进结算'
L='立创同料号对比行；未核1+或起订'
B='百能云芯，所示起订档'
data=[]
def item(ref,brand,v,pack,source,url,detail='',old=None):
 refs=ref.split()
 q=len(refs);v=D(v)
 mpn={components[r]['mpn'] for r in refs};assert len(mpn)==1
 old_cost=D(old) if old is not None else q*v
 data.append([' '.join(refs),brand,mpn.pop(),q,v,pack or '',v*pack if pack else '',q*v,old_cost,old_cost-q*v,source,url,detail])
item('D1','Diodes','0.551',0,L,'https://item.szlcsc.com/3362641.html')
item('D2','Nexperia','0.924',5,T,'https://www.taouq.com/id-k3K4z4bwiYtaYY7pBn0IG6nSPtJ-k5v00GfgNRwN4j5ck/','4.62/5；核原厂及,215后缀')
item('D3 D4 D5 D6','UMW 友台','0.20',10,T,'https://www.taouq.com/w-PESD5V0U1BA/','UMW 发10只，原价2，未计券。原 D3 Nexperia PESD5V0S2BT,215；D4/5 PESD5V0U1BA,115','12.91')
item('J1','JST','1.50',0,T,'https://www.taouq.com/id-aDqQQapfotMJYWpaWxTQQmfjty-YA3ppxSdQR2zPDOcz/','原厂/后缀/包装需确认')
item('J2','JST','0.55',0,T,'https://www.taouq.com/id-6ov2Wo3F8tGRNo5gamtw4Oiot3-XNReeAC09pxxk8zi6/','原厂/后缀/包装需确认')
item('J3','XUNPU 讯普','0.3085',1,B,'https://www.icdeal.com/product/117649897428555.html','同页关联 TF-115-BCP9 1+ 档，非5+的另一报价；原 DM3AT-SF-PEJM5','4.68')
item('J4','HRO 韩荣','1.3284',5,B,'https://m.icdeal.com/product/116103707823161.html','5+，核对 C165948 厂图；原 GCT USB4105-GF-A','6.62')
item('L1','Bourns','1.2993',0,L,'https://item.szlcsc.com/306470.html')
item('Q1','Nexperia','0.99',1,'得捷中国 1+','https://www.digikey.cn/zh/products/detail/nexperia-usa-inc/BC857B-215/763242')
item('SW1 SW2','XUNPU 讯普','0.3579',10,B,'https://www.icdeal.com/product/116103706327098.html','10+；原 KMR221GLFS ×2','7.0942')
item('U1','Espressif 乐鑫','16.69',0,T,'https://tao.hooos.com/goods_g7rgXJYu3t2ZMKzreBUoo6catr-oMZ778FBA3yAvrJtY.html','N4 板载天线，不选02U；核具体选项')
item('U2','TI','0.36',0,T,'https://www.taouq.com/id-o5ne4NJtrtK9XpjqvyfDDetntN-mOZQQNu7k8dgVbzHJ/','核5脚DBV，非P')
item('U3','TI','2.51',0,T,'https://tao.hvcis.com/goods-Od7zRRGszt6nD8JMNzuN4DfMtJ-4RDrrQFyogVd4NXCp.html','核230原厂，不可换231')
item('U4','WCH 沁恒','8.39',1,'亚泰盈科 #539603 1+','https://szytsc.com/catalog/576/?page=4','CH9101U SSOP28；原 FT230XS-R + 600R 磁珠按12 + 0.0418计','12.0418')
item('U5','TI','1.38',0,T,'https://www.taouq.com/id-0DN7J63C7t8bBeKzv4i0qWT2t6-zzQnnasoRkpaXo2FR/','核DRL8')
item('U6','TI','2.49',0,T,'https://www.taouq.com/id-yb7o09qsRt2KRrkg7eSoodFvtA-KaykkBHwmv0OPd4Cp/','核高有效非锁死')
item('U7 U10','TI','1.04',2,'得捷中国 1+，单板用2只','https://www.digikey.cn/zh/products/detail/texas-instruments/SN74LVC1G126DBVR/385722','原 TXU0202DCUR ×1','5.0496')
item('U8','TI','1.10',0,T,'https://www.taouq.com/id-X25mrXAsGtXaj4xop7uVY6UBtg-VeR99wckXJ5MyQdsg/','核DBVR')
item('U9','TI','0.5163',0,L,'https://item.szlcsc.com/4321278.html')
actual={r for r,d in components.items() if not d.get('dnp') and d['mpn']!='—' and r[0] not in 'RC'}
refs=[r for row in data for r in row[0].split()]
assert len(refs)==len(actual)==24 and set(refs)==actual
with open(ROOT/'outputs/BOM-Cost-No-RC.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['位号','指定厂牌','目标MPN','单板数量','折算单价(元)','按已知档位供一板购买量','该数量花费(元)','Rev E单板(元)','Rev D对应组(元)','差额(元)','样本 2026-12-14','样本网址','备注；空白档位不代表1只起订'])
 w.writerows(data)
 w.writerow(['合计（按板耗）','','',len(actual),'','','']+[sum(r[i] for r in data) for i in [7,8,9]])
assert sum(r[7] for r in data)==D('44.4833') and sum(r[8] for r in data)==D('79.2562')
print('Verified: 19 groups / 24 non-RC parts. No shipping, card, labor or bare PCB.')
for key in [True,False]:print(key,sum(r[7] for r in data if (r[10]==T)==key))
print('Changed groups, outlay:',sum(r[6] for r in data if r[9]))
