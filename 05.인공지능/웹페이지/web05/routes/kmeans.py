from flask import Blueprint, render_template, send_file, request
from io import BytesIO
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
plt.switch_backend('agg')
bp = Blueprint('kmeans', __name__, url_prefix='/kmeans')


def model_kmeans(K):
    from sklearn.cluster import KMeans
    kmeans = KMeans(n_clusters=K, random_state=0)

    dataset = pd.read_csv('data/KMeansData.csv')
    X = dataset.iloc[:, [0,1]].values

    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    X_trans = scaler.fit_transform(X)
    kmeans.fit(X_trans)

    centers_org = scaler.inverse_transform(kmeans.cluster_centers_)
    return kmeans, X, X_trans, centers_org

@bp.route('/cluster')
def cluster():
    inertia_list=[] #중심점에서 각 점들까지의 거리 제곱의 합
    for i in range(1, 11, 1):
        kmeans, X, X_trans, centers_org = model_kmeans(i)
        kmeans.fit(X_trans)
        inertia_list.append(kmeans.inertia_)

    x = list(range(1, 11, 1))
    y = inertia_list

    plt.figure(figsize=(5,3))
    plt.plot(x,y,marker='o', color='green')
    plt.xticks([x for x in range(1, 11, 1)])
    plt.grid(True, ls='--', lw=0.5)
    plt.xlabel('K(n_cluster)')
    plt.ylabel('inertia')
    # plt.show()
    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')

@bp.route('/graph')
def graph():
    no = int(request.args['no'])
    kmeans, X_org, X_trans, centers_org = model_kmeans(no)
    y_pred = kmeans.fit_predict(X_trans)

    plt.figure(figsize=(10,7))
    for i in range(no):
        index = np.where(y_pred==i)
        x=X_org[index, 0]
        y=X_org[index, 1]
        plt.scatter(x,y, s=200, ec='black')
        cx = centers_org[i, 0]
        cy = centers_org[i, 1]
        plt.scatter(cx,cy,color='yellow', s=600, marker='s', ec='black',alpha=0.9)
        plt.text(cx,cy,i, ha='center', va='center', color='black', size=15)
        plt.xlabel('hour')
        plt.ylabel('socre')

    for idx, x in enumerate(X_org):
        plt.text(x[0], x[1], idx, ha='center', va='center', size=9, color='w')
    # plt.show()
    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')

@bp.route('/data')
def data():
    no = int(request.args['no'])
    kmeans, X_org, X_trans, centers_org = model_kmeans(no)
    y_pred = kmeans.fit_predict(X_trans)

    df = pd.read_csv('data/K-평균.csv')
    df['그룹'] = y_pred
    df = df[:10]
    table = df.to_html(classes='dataframe table table-hover', index=False)
    data = {'table':table}
    return data

@bp.route('/')
def kmeans():
    df = pd.read_csv('data/K-평균.csv')
    df = df[:10]
    table = df.to_html(classes='dataframe table table-hover', index=False)
    return render_template('index.html', pageName='kmeans.html', title='K-평균', table=table)