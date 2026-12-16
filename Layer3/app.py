"""Start with python Layer3/app.py from Code. Flask preferred; stdlib fallback."""
import json,csv,io,mimetypes
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from config import DATA,FRONTEND
from prediction import analyze
from database import save,history,clear,connect
from analytics import summary

def dispatch(method,path,payload=None):
    path=path.split('?')[0]
    if method=='GET':
        if path=='/':return 200,'text/html; charset=utf-8',(FRONTEND/'templates'/'index.html').read_bytes()
        for prefix,root in [('/static/',FRONTEND/'static'),('/figures/',DATA/'figures')]:
            if path.startswith(prefix):
                file=root/path[len(prefix):]
                if file.is_file() and file.resolve().parent==root.resolve():return 200,mimetypes.guess_type(file)[0] or 'application/octet-stream',file.read_bytes()
        if path=='/api/metrics':return 200,'application/json',(DATA/'results'/'metrics.json').read_bytes()
        if path=='/api/history':return response(history())
        if path=='/api/analytics':return response(summary())
        if path=='/api/export':
            s=io.StringIO();w=csv.writer(s);w.writerow(['id','created','review','overall','aspects']);
            for r in history():
                text=r['review'];text="'"+text if text.lstrip().startswith(('=','+','-','@')) else text;w.writerow([r['id'],r['created'],text,r['result']['overall'],json.dumps(r['result']['aspects'])])
            return 200,'text/csv; charset=utf-8',s.getvalue().encode()
    if method=='POST' and path=='/api/analyze':
        try:
            review=(payload or {}).get('review','');result=analyze(review)
            if (payload or {}).get('save',True):save(review,result)
            return response(result)
        except (ValueError,AttributeError) as e:return response({'error':str(e)},400)
    if method=='POST' and path=='/api/clear':clear();return response({'ok':True})
    return response({'error':'Not found'},404)

def response(value,status=200):return status,'application/json',json.dumps(value,ensure_ascii=False).encode()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):self.handle_request('GET')
    def do_POST(self):self.handle_request('POST')
    def handle_request(self,method):
        try:
            size=int(self.headers.get('Content-Length',0));payload=json.loads(self.rfile.read(size)) if method=='POST' and 0<size<=50000 else None
            status,typ,body=dispatch(method,self.path,payload) if size<=50000 else response({'error':'Request too large'},413)
        except (ValueError,TypeError):status,typ,body=response({'error':'Invalid JSON'},400)
        self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(body)))
        if self.path=='/api/export':self.send_header('Content-Disposition','attachment; filename=dinesense_history.csv')
        self.end_headers();self.wfile.write(body)

def create_flask_app():
    from flask import Flask,request,Response
    app=Flask(__name__,static_folder=None);app.config['MAX_CONTENT_LENGTH']=50000
    @app.route('/',defaults={'path':''},methods=['GET','POST'])
    @app.route('/<path:path>',methods=['GET','POST'])
    def route(path):
        status,typ,body=dispatch(request.method,'/'+path,request.get_json(silent=True) if request.method=='POST' else None)
        r=Response(body,status=status,content_type=typ)
        if path=='api/export':r.headers['Content-Disposition']='attachment; filename=dinesense_history.csv'
        return r
    return app

if __name__=='__main__':
    connect().close()
    try: app=create_flask_app()
    except ImportError:
        print('Flask unavailable: local HTTP fallback on http://127.0.0.1:5000',flush=True);ThreadingHTTPServer(('127.0.0.1',5000),Handler).serve_forever()
    else:app.run(host='127.0.0.1',port=5000,debug=False)
