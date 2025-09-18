from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, IntegerField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional
from app.models import Category

class ChallengeForm(FlaskForm):
    name = StringField('Challenge Name', validators=[DataRequired(), Length(min=1, max=100)])
    description = TextAreaField('Description', validators=[DataRequired()])
    flag = StringField('Flag', validators=[DataRequired(), Length(min=5, max=200)])
    base_points = IntegerField('Base Points', validators=[DataRequired(), NumberRange(min=10, max=1000)])
    category_id = SelectField('Category', coerce=int, validators=[DataRequired()])
    author = StringField('Author', validators=[Optional(), Length(max=100)])
    hints = TextAreaField('Hints (one per line)', validators=[Optional()])
    challenge_file = FileField('Challenge File', validators=[Optional(), FileAllowed(['zip', 'tar', 'gz', 'txt', 'pdf', 'jpg', 'png'])])
    is_active = BooleanField('Active', default=True)
    submit = SubmitField('Save Challenge')
    
    def __init__(self, *args, **kwargs):
        super(ChallengeForm, self).__init__(*args, **kwargs)
        self.category_id.choices = [(c.id, c.name) for c in Category.query.all()]

class CategoryForm(FlaskForm):
    name = StringField('Category Name', validators=[DataRequired(), Length(min=1, max=50)])
    description = TextAreaField('Description', validators=[Optional()])
    color = StringField('Color (hex)', validators=[Optional(), Length(min=7, max=7)])
    submit = SubmitField('Save Category')

class UserManagementForm(FlaskForm):
    username = StringField('Username', validators=[Optional(), Length(min=3, max=80)])
    is_admin = BooleanField('Admin Status')
    submit = SubmitField('Update User')

class AnnouncementForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(min=1, max=200)])
    content = TextAreaField('Content', validators=[DataRequired()])
    is_active = BooleanField('Active', default=True)
    submit = SubmitField('Save Announcement')