# from website import create_app
#
# app=create_app()
# if __name__=='__main__':
#     app.run(debug=True)  #da raboti samo ako ga run ovj file, a ne i ako mu napp import
#
#

from website import create_app

app = create_app()
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
