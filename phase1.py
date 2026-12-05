import argparse, csv, hashlib, io, json, time, zipfile
from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path, PurePosixPath
import cv2
import numpy as np
from PIL import Image
from skimage.color import rgb2lab, deltaE_ciede2000

CLASSES={'blackspot':1578,'colorshift':1712,'friction':398,'hair':1046,'line':178,'pinhole':411}
# documented split counts computed from individual class table, not a selection criterion
SPLITS={'train':1262+1380+318+836+143+328,'val':158+163+39+105+17+41,'test':158+169+41+105+18+42}

def sha(x): return hashlib.sha256(x).hexdigest()
def audit(src, out):
    if not src.is_file() and not src.is_dir():
        raise FileNotFoundError('Audit source is not an existing file or directory')
    with ExitStack() as stack:
        archive = stack.enter_context(zipfile.ZipFile(src)) if src.is_file() else None
        return _audit(src, out, archive)


def _audit(src, out, z):
    out.mkdir(parents=True,exist_ok=True)
    if z:
        names=z.namelist(); read=z.read
    else:
        names=[p.relative_to(src).as_posix() for p in src.rglob('*') if p.is_file()]; read=lambda n:(src/n).read_bytes()
    slots=defaultdict(list)
    for n in names:
        p=PurePosixPath(n); parts=p.parts
        if p.suffix.lower() not in {'.png','.jpg','.jpeg','.tif','.tiff','.bmp'}: continue
        for i in range(len(parts)-2):
            if parts[i] in SPLITS and parts[i+1] in {'A','B','OUT'}:
                slots[(parts[i],'/'.join(parts[i+2:]),parts[i+1])].append(n); break
    pairs=sorted({(s,n) for s,n,_ in slots}); counts=Counter(); classes=Counter(); issues=Counter(); dims=Counter(); hashsets=defaultdict(set); rows=[]; hashrows=defaultdict(list)
    for s,n in pairs:
        counts[s]+=1; classes[(s,Path(n).name.split('_')[0].lower())]+=1
        row={'split':s,'name':n,'status':'ok','width':'','height':'','mask_positive_pixels':'','mask_values':''}
        try:
            if any(len(slots.get((s,n,k),[]))!=1 for k in ('A','B','OUT')): raise ValueError('missing_or_duplicate_triplet_member')
            ims=[]
            for k in ('A','B','OUT'):
                raw=read(slots[(s,n,k)][0]); im=Image.open(io.BytesIO(raw)); im.load(); arr=np.array(im.convert('RGB') if k!='OUT' else im)
                ims.append(arr)
                if k!='OUT':
                    h=sha(str(arr.shape).encode()+arr.tobytes()); hashsets[h].add(s); hashrows[h].append((s,n,k))
            a,b,m=ims
            if a.shape!=b.shape or a.shape[:2]!=m.shape[:2]: raise ValueError('shape_mismatch')
            if m.ndim==3:
                if not np.all(m==m[:,:,:1]): raise ValueError('nonidentical_mask_channels')
                m=m[:,:,0]
            vals=np.unique(m); row['mask_values']=';'.join(map(str,vals.tolist()))
            if not (set(vals.tolist())<={0,1} or set(vals.tolist())<={0,255}): raise ValueError('nonbinary_mask')
            row['mask_positive_pixels']=int((m>0).sum()); row['height'],row['width']=a.shape[:2]; dims[str(a.shape[:2])]+=1
            if not np.any(m): issues['empty_mask']+=1
            if np.array_equal(a,b) and np.any(m): issues['identical_pair_nonempty_mask']+=1
        except Exception as e:
            row['status']=str(e); issues[str(e)]+=1
        rows.append(row)
    cross={h:hashrows[h] for h,v in hashsets.items() if len(v)>1}
    summary={'archive':str(src),'md5':None,'pair_counts':dict(counts),'expected_counts':SPLITS,'class_counts':{f'{s}/{c}':v for (s,c),v in classes.items()},'dimensions':dict(dims),'issues':dict(issues),'cross_split_exact_image_groups':len(cross),'warning':'Exact pixel hash only; does not rule out near-duplicate/design/source leakage. Counts include candidate filenames with missing members.'}
    if z:
        md5=hashlib.md5();
        with src.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''):md5.update(chunk)
        summary['md5']=md5.hexdigest();summary['expected_md5']='157ee2371e1fad27b77442a78d7ee63c';summary['md5_matches']=summary['md5']==summary['expected_md5']

    (out/'audit_summary.json').write_text(json.dumps(summary,indent=2));(out/'cross_split_exact.json').write_text(json.dumps(cross,indent=2))
    with (out/'audit_rows.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['split','name','status','width','height','mask_positive_pixels','mask_values']);w.writeheader();w.writerows(rows)
    print(json.dumps(summary,indent=2))

def sample():
    im=np.full((256,384,3),(240,226,194),np.uint8)
    cv2.rectangle(im,(8,8),(375,47),(29,91,57),-1);cv2.rectangle(im,(8,211),(375,247),(29,91,57),-1)
    cv2.putText(im,'TOMATO PASTE',(58,37),cv2.FONT_HERSHEY_SIMPLEX,.8,(250,248,225),2,cv2.LINE_AA)
    for x,y,r in [(127,131,55),(223,143,48),(280,109,30)]:
        cv2.circle(im,(x,y),r,(190,35,38),-1,cv2.LINE_AA);cv2.ellipse(im,(x-15,y-16),(8,15),35,0,360,(230,84,66),-1,cv2.LINE_AA)
        cv2.line(im,(x-18,y-r+8),(x+18,y-r+8),(36,109,44),7,cv2.LINE_AA)
    cv2.putText(im,'NET 800 g',(109,236),cv2.FONT_HERSHEY_SIMPLEX,.7,(250,248,225),2,cv2.LINE_AA)
    return im

def synthetic(out):
    out.mkdir(parents=True,exist_ok=True); ref=sample(); h,w=ref.shape[:2]; no=np.zeros((h,w),np.uint8); cases=[]
    def add(name,img,mask,shift=(0,0)): cases.append((name,img,mask,shift))
    add('identical',ref.copy(),no.copy())
    a=ref.copy();m=no.copy();cv2.circle(m,(190,85),5,1,-1);a[m>0]=[25,25,25];add('ink_spot',a,m)
    a=ref.copy();m=no.copy();cv2.line(m,(98,110),(151,153),1,3);a[m>0]=[240,226,194];add('scratch',a,m)
    a=ref.copy();m=no.copy();cv2.rectangle(m,(108,121),(146,145),1,-1);a[m>0]=[206,61,38];add('local_color_change',a,m)
    a=np.clip(ref.astype(float)*.86,0,255).astype(np.uint8);add('illumination_only',a,no.copy())
    a=cv2.warpAffine(ref,np.float32([[1,0,3],[0,1,2]]),(w,h),borderMode=cv2.BORDER_REFLECT);add('translation_only',a,no.copy(),(3,2))
    cv2.imwrite(str(out/'reference.png'),cv2.cvtColor(ref,cv2.COLOR_RGB2BGR)); rows=[]; lab=rgb2lab(ref)
    for name,img,gt,shift in cases:
        for mode in ('raw','known_translation_corrected'):
            t=time.perf_counter(); target=img
            if mode=='known_translation_corrected' and shift!=(0,0):target=cv2.warpAffine(img,np.float32([[1,0,-shift[0]],[0,1,-shift[1]]]),(w,h),borderMode=cv2.BORDER_REFLECT)
            d=deltaE_ciede2000(lab,rgb2lab(target)); pred=d>5; valid=np.ones((h,w),bool);valid[:5]=False;valid[-5:]=False;valid[:,:5]=False;valid[:,-5:]=False
            p=pred&valid;g=(gt>0)&valid;tp=int((p&g).sum());fp=int((p&~g).sum());fn=int((~p&g).sum());union=tp+fp+fn
            rows.append({'case':name,'mode':mode,'tp':tp,'fp':fp,'fn':fn,'iou':round(tp/union,4) if union else None,'false_positive_rate':round(fp/max(1,int((valid&~g).sum())),6),'mean_delta_e00':round(float(d[valid].mean()),4),'elapsed_ms':round((time.perf_counter()-t)*1000,2)})
            if mode=='raw':
                cv2.imwrite(str(out/f'{name}_target.png'),cv2.cvtColor(img,cv2.COLOR_RGB2BGR));cv2.imwrite(str(out/f'{name}_mask.png'),gt*255);cv2.imwrite(str(out/f'{name}_pred.png'),pred.astype(np.uint8)*255)
    with (out/'synthetic_metrics.csv').open('w',newline='') as f:
        wri=csv.DictWriter(f,fieldnames=list(rows[0]));wri.writeheader();wri.writerows(rows)
    print(json.dumps(rows,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='mode',required=True);a=sub.add_parser('audit');a.add_argument('source',type=Path);a.add_argument('--out',type=Path,default=Path('audit_output'));s=sub.add_parser('synthetic');s.add_argument('--out',type=Path,default=Path('synthetic_output'));args=p.parse_args();audit(args.source,args.out) if args.mode=='audit' else synthetic(args.out)
