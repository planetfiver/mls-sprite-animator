from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse
from PIL import Image
from pathlib import Path
import uuid, zipfile, io, json

app = FastAPI(title='MLS Sprite Animator', version='1.0.0')
BASE = Path('/tmp/mls-sprite-jobs'); BASE.mkdir(exist_ok=True)

@app.get('/')
def home():
    return {'name':'MLS Sprite Animator','status':'online','defaults':{'animation':'Walking','fps':30,'frames':48,'sheet':'8x6','formats':['PNG','GIF']},'note':'Upload genuine animation frames to assemble and export. This service does not invent poses from one still image.'}

@app.get('/health')
def health(): return {'ok':True}

@app.post('/export')
async def export_frames(files: list[UploadFile] = File(...), fps: int = Form(30), columns: int = Form(8), frame_width: int = Form(256), frame_height: int = Form(256)):
    if len(files)<2: raise HTTPException(400,'Upload at least 2 animation frames.')
    if len(files)>120: raise HTTPException(400,'Maximum 120 frames per export.')
    if not 1<=fps<=60 or not 1<=columns<=12: raise HTTPException(400,'FPS must be 1-60 and columns 1-12.')
    job=BASE/str(uuid.uuid4()); job.mkdir(); frames=[]
    for upload in files:
        try:
            im=Image.open(io.BytesIO(await upload.read())).convert('RGBA')
            im.thumbnail((frame_width,frame_height),Image.Resampling.LANCZOS)
            canvas=Image.new('RGBA',(frame_width,frame_height),(0,0,0,0))
            canvas.alpha_composite(im,((frame_width-im.width)//2,frame_height-im.height))
            frames.append(canvas)
        except Exception: raise HTTPException(400,f'Invalid image frame: {upload.filename}')
    rows=(len(frames)+columns-1)//columns
    sheet=Image.new('RGBA',(columns*frame_width,rows*frame_height),(0,0,0,0))
    for i,frame in enumerate(frames): sheet.alpha_composite(frame,((i%columns)*frame_width,(i//columns)*frame_height))
    png=job/'sprite-sheet.png'; sheet.save(png,'PNG',optimize=True)
    gif=job/'animation.gif'; frames[0].save(gif,save_all=True,append_images=frames[1:],duration=max(1,round(1000/fps)),loop=0,disposal=2,optimize=False)
    report={'frames':len(frames),'fps':fps,'columns':columns,'rows':rows,'frame_size':[frame_width,frame_height],'alpha_channel':True,'gif_loop':0,'all_frames_decoded':True,'duplicate_detection':'Not performed. Review frames visually.'}
    (job/'report.json').write_text(json.dumps(report,indent=2))
    bundle=job/'mls-sprite-export.zip'
    with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
        z.write(png,'sprite-sheet.png'); z.write(gif,'animation.gif'); z.write(job/'report.json','report.json')
    return FileResponse(bundle,media_type='application/zip',filename='mls-sprite-export.zip')
