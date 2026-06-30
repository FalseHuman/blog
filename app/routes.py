from flask import render_template, url_for, flash, redirect, request
from app import app, db
from app.forms import LoginForm, ArticleForm
from app.models import User, Article
from flask_login import login_user, current_user, logout_user, login_required

@app.route('/')
def index():
    articles = Article.query.all()
    tags = {tag for article in articles for tag in article.tags.split(',')}
    return render_template('index.html', articles=articles, tags=tags)

@app.route('/article/<int:article_id>')
def article(article_id):
    article = Article.query.get_or_404(article_id)
    return render_template('article.html', article=article)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.password == form.password.data:
            login_user(user)
            return redirect(url_for('admin'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('admin/login.html', form=form)

@app.route('/admin')
@login_required
def admin():
    articles = Article.query.all()
    return render_template('admin/article_list.html', articles=articles)

@app.route('/admin/article/new', methods=['GET', 'POST'])
@login_required
def new_article():
    form = ArticleForm()
    if form.validate_on_submit():
        article = Article(title=form.title.data, content=form.content.data, tags=form.tags.data)
        db.session.add(article)
        db.session.commit()
        flash('Your article has been created!', 'success')
        return redirect(url_for('admin'))
    return render_template('admin/article_form.html', form=form)

@app.route('/admin/article/<int:article_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_article(article_id):
    article = Article.query.get_or_404(article_id)
    form = ArticleForm()
    if form.validate_on_submit():
        article.title = form.title.data
        article.content = form.content.data
        article.tags = form.tags.data
        db.session.commit()
        flash('Your article has been updated!', 'success')
        return redirect(url_for('admin'))
    elif request.method == 'GET':
        form.title.data = article.title
        form.content.data = article.content
        form.tags.data = article.tags
    return render_template('admin/article_form.html', form=form)

@app.route('/admin/article/<int:article_id>/delete', methods=['POST'])
@login_required
def delete_article(article_id):
    article = Article.query.get_or_404(article_id)
    db.session.delete(article)
    db.session.commit()
    flash('Your article has been deleted!', 'success')
    return redirect(url_for('admin'))

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(error):
    return render_template('500.html'), 500