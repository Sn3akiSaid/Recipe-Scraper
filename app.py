from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from script import _run_scraper_

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///test.db"  # /// - relative path
db = SQLAlchemy(app)


class Recipe(db.Model):
    __tablename__ = "recipe_table"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)

    name = db.Column(db.String(200))

    ingredients = db.relationship("Ingredient", back_populates="recipe")
    date_added = db.Column(db.DateTime, default=datetime.now)

    # initialize the object
    def __init__(self, content):
        self.content = content

    # Every time a new element is made it will return recipe and id of that recipe that's been created
    def __repr__(self):
        return f"<Recipe {self.id}>"


class Ingredient(db.Model):
    __tablename__ = "ingredient_table"

    id = db.Column(db.Integer, primary_key=True)
    ingredient = db.Column(db.String(200), nullable=False)

    recipe_id = db.Column(db.Integer, db.ForeignKey("recipe_table.id"))

    # Make relationship with back_populates
    recipe = db.relationship("Recipe", back_populates="ingredients")

    # initialize the object
    def __init__(self, ingredient, recipe_id):
        self.ingredient = ingredient
        self.recipe_id = recipe_id

    # Every time a new element is made it will return recipe and id of that recipe that's been created
    def __repr__(self):
        return f"<Ingredient {self.id}>"


def load_recipe_url():
    recipe_url_content = request.form["content"]
    RecipeObject = Recipe(content=recipe_url_content)
    return recipe_url_content, RecipeObject


@app.route("/", methods=["POST", "GET"])
# python decorator - decorate or add functionality to function we will add
# Can also send data to db
def index():
    if request.method == "POST":
        # recipeURL = request.form["content"]
        # newRecipe = Recipe(content=recipeURL)

        recipeURL, newRecipe = load_recipe_url()
        if recipeURL:
            scraped_ingredients_list = _run_scraper_(recipeURL)

        try:
            db.session.add(newRecipe)
            db.session.commit()
            # for ingredient in scraped_ingredients_list:
            #     ingredients = Ingredient(ingredient=ingredient, recipe_id=newRecipe.id)
            #     db.session.add(ingredients)
            build_ingredients(scraped_ingredients_list, newRecipe.id)
            # db.session.commit()
            return redirect("/")
        except Exception as e:
            return f"There was an issue adding your recipe: {e}"
    else:
        # Looks at db contents in order of when they were created and return all
        recipes = Recipe.query.order_by(Recipe.date_added).all()
        return render_template("index.html", recipes=recipes)


@app.route("/delete/<int:id>")
def delete(id):
    recipe_to_delete = Recipe.query.get_or_404(id)

    try:
        db.session.delete(recipe_to_delete)
        db.session.commit()
        return redirect("/")
    except Exception as e:
        return f"There was an issue adding your recipe: {e}"


# @app.route("/update/<int:id>", methods=["GET", "POST"])
# def update(id):
#     recipe = Recipe.query.get_or_404(id)
#     if request.method == "POST":
#         recipe.content = request.form["content"]
#         try:
#             db.session.commit()
#             return redirect("/")
#         except Exception as e:
#             return f"There was an issue adding your recipe: {e}"
#     else:
#         return render_template("update.html", recipe=recipe)


def build_ingredients(scraped_list: list, recipe_id: int):
    for ingredient in scraped_list:
        ingredients = Ingredient(ingredient=ingredient, recipe_id=recipe_id)
        db.session.add(ingredients)
    db.session.commit()


@app.route("/view_recipe/<int:id>", methods=["GET", "POST"])
def view_recipe(id):
    recipe = Recipe.query.get_or_404(id)
    recipe_ingredients = recipe.ingredients
    if request.method == "POST":
        # newRecipeURL = request.form["content"]
        # newRecipe = Recipe(content=newRecipeURL)
        newRecipeURL, newRecipe = load_recipe_url()
        if newRecipeURL:
            scraped_ingredients_list = _run_scraper_(newRecipeURL)
        try:
            db.session.delete(recipe)
            db.session.add(newRecipe)
            db.session.commit()
            build_ingredients(scraped_ingredients_list, newRecipe.id)
            # for ingredient in scraped_ingredients_list:
            #     ingredients = Ingredient(ingredient=ingredient, recipe_id=newRecipe.id)
            #     db.session.add(ingredients)
            # db.session.commit()
            return redirect(f"/view_recipe/{newRecipe.id}")
        except Exception as e:
            return f"There was an issue opening your recipe: {e}"
    else:
        return render_template(
            "view_recipe.html", recipe=recipe, ingredients=recipe_ingredients
        )


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
