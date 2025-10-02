from flask import Flask, render_template, request
from naverapi import getNew
from model import createModel
import re

app = Flask(__name__, template_folder='temp', static_folder='static')

vector, model = createModel()

@app.route('/predict')
def predict():
    text = request.args['text']
    find_text = re.findall(r'[가-힣]+', text)
    join_text = [' '.join(find_text)]
    vector_text = vector.transform(join_text)
    pred = model.predict(vector_text)
    if pred[0]==0:
        return '부정'
    elif pred[0]==1:
        return '긍정'

# @app.route('/predict')
# def predict():
#     text = request.args.get('text', '')
#     if not text:
#         return '텍스트 없음', 400
#     find_text = re.findall(r'[가-힣]+', text)
#     if not find_text:
#         return '한글 텍스트 없음', 400
#     join_text = [' '.join(find_text)]
#     vector_text = vector.transform(join_text)
#     pred = model.predict(vector_text)
#     return '긍정' if pred[0]==1 else '부정'

@app.route('/search')
def search():
    page = int(request.args['page'])
    start = (page-1) * 5 +1
    query = request.args['query']
    items, total = getNew(query, start, 5)
    data = {'items':items, 'total':total}
    return data

@app.route('/')
def index():
    return render_template('index.html', pageName='home.html', title='감성분석')

if __name__=='__main__':
    app.run(port=5000, debug=True)