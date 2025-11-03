# o que faz cada importação:
# Flask: framework web para Python
# request: permite acessar os dados da requisição HTTP
# jsonify: converte dados Python em JSON para resposta HTTP
# SQLAlchemy: ORM (Object Relational Mapper) para interagir com o banco de dados
# CORS: permite requisições de diferentes origens (Cross-Origin Resource Sharing)
# UserMixin: classe base para usuários no Flask-Login
# login_user: função do Flask-Login para autenticar usuários
# LoginManager: gerencia o login de usuários no Flask-Login
# login_required: decorador do Flask-Login para proteger rotas que requerem autenticação


from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_login import UserMixin, login_user, LoginManager, login_required, logout_user, current_user

application = Flask(__name__)   

application.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
#application.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'  # Banco de dados em memória para testes
application.config['SECRET_KEY'] = 'my_secret_key_123'  # Necessário para o Flask-Login e outras funcionalidades de segurança
login_manager = LoginManager()
db = SQLAlchemy(application)
# Adicione este bloco no seu arquivo application.py
# (Logo após a criação do objeto 'application')

from flask import g # 'g' é a variável global da requisição

@application.before_request
def create_database_on_first_request():
    if not hasattr(g, 'db_created'):
        with application.app_context():
            db.create_all()
        g.db_created = True
login_manager.init_app(application)
login_manager.login_view = 'login'  # Define a rota de login para o Flask-Login

CORS(application)  # Permite requisições de diferentes origens ou outros sistemas(Cross-Origin Resource Sharing)

# Definir o modelo de dados para o produto
# A classe Product representa a tabela de produtos no banco de dados
# Cada instância da classe Product representa uma linha na tabela
# Os atributos da classe representam as colunas da tabela
class Product(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float(2), nullable = False)
    description = db.Column(db.Text, nullable=True)

# criar o banco de dados e as tabelas
# No terminal execute:
#flask shell
#db.create_all()
#db.session.commit() - serve para efetivar as alterações no banco de dados
# Isso cria o banco de dados e a tabela Product se ainda não existirem.
# A tabela será criada no mesmo diretório do arquivo app.py com o nome produtos.db
# Para sair do shell do Flask, use o comando exit()

# definir modelo de dados para o usuario
class User(db.Model, UserMixin): #(id, username, password)
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False) 
    cart = db.relationship('cartItem', backref='user', lazy=True)  # Relacionamento com a tabela cartItem 

class cartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Define o relacionamento com a tabela User
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)


# Carregar o usuário pelo ID
@login_manager.user_loader  
def load_user(user_id):
    # Função que o Flask-Login usa para carregar o usuário com base no ID
    return User.query.get(int(user_id))

@application.route('/')
def initial():
    return "Welcome to the E-commerce API"

@application.route('/logout', methods=['POST'])
@login_required  # Protege a rota para que apenas usuários autenticados possam fazer logout
def logout():
    # Função para desautenticar o usuário
    # O Flask-Login gerencia o logout do usuário
    # O decorador @login_required garante que apenas usuários autenticados possam acessar essa rota
    logout_user()
    return jsonify({'message': 'Logout successful'}), 200   


# Rota para Criar Usuário
@application.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already exists'}), 409

    # Observação: Em produção, a senha deve ser hasheada (criptografada)!
    new_user = User(username=username, password=password)
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({'message': 'User registered successfully'}), 201

@application.route('/login', methods=['POST'])
def login():
    # Função para autenticar o usuário
    data = request.json
    user = User.query.filter_by(username=data.get('username')).first()
    # Aqui usamos o método filter_by para buscar o usuário pelo nome de usuário
    # O método first() retorna o primeiro resultado ou None se não houver resultados
    #💡Verifica se o usuário EXISTE (user is not None) antes de tentar acessar user.password
    if user is not None and data.get('password') == user.password:
             login_user(user)
             return jsonify({'message': 'Login successful', 'user_id': user.id}), 200 
             
    # 💡 MELHORIA NA MENSAGEM: Usamos uma mensagem mais amigável, mesmo em caso de erro.
    return jsonify({'message': 'Authentication failed. Please check your username and password.'}), 401
    

# Importar o Flask e o SQLAlchemy para criar a aplicação web e gerenciar o banco de dados

@application.route('/api/products/add', methods=['POST'])
@login_required  # Protege a rota para que apenas usuários autenticados possam adicionar produtos
def add_product():
    # Função para adicionar um produto ao banco de dados
    data = request.json
    if "name" in data and "price" in data:
        product = Product(name = data["name"], price = data["price"], description = data.get("description", ""))
        db.session.add(product)
        db.session.commit()
        return jsonify({'message': 'Product added successfully'}), 201
    return jsonify({'error': 'Invalid new_product data'}), 400    


@application.route('/api/products/delete/<int:product_id>', methods=['DELETE'])  
@login_required  # Protege a rota para que apenas usuários autenticados possam deletar produtos  
def delete_product(product_id):
    # Função para deletar um produto do banco de dados
    product = Product.query.get(product_id)
    if product:
        db.session.delete(product)
        db.session.commit()
        return jsonify({'message': 'Product deleted successfully'}), 200 # 200 é facultativo pois é o padrão
    return jsonify({'error': 'Product not found'}), 404

@application.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    # Função para obter um produto específico do banco de dados
    product = Product.query.get(product_id)
    if product:
        return jsonify({
            'id': product.id,
            'name': product.name,
            'price': product.price,
            'description': product.description
        }), 200
    return jsonify({'error': 'Product not found'}), 404

@application.route('/api/products/update/<int:product_id>', methods=['PUT'])  
@login_required  # Protege a rota para que apenas usuários autenticados possam atualizar produtos  
def update_product(product_id):
    # Função para atualizar um produto no banco de dados
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    data = request.json
    product = Product.query.get(product_id)      
    if product:
        if "name" in data:
            product.name = data["name"]         
        if "price" in data:
            product.price = data["price"]        
        if "description" in data:
            product.description = data.get("description", "")
        db.session.commit()
        return jsonify({'message': 'Product updated successfully'}), 200
    return jsonify({'error': 'Invalid product data'}), 400

@application.route('/api/products', methods=['GET'])
def get_all_products():
    # Função para listar todos os produtos do banco de dados
    # aqui usamos list comprehension
    products = Product.query.all()
    return jsonify([{    
        'id': product.id,
        'name': product.name,
        'price': product.price,
        # 'description': product.description - retirado aqui pq não foi declarado como obrigatório no modelo.
    } for product in products]), 200    

'''Outra maneira de fazer essa função seria:
@app.route('/api/products', methods=['GET'])
def get_all_products():
    products = Product.query.all()
    return jsonify([product.to_dict() for product in products]), 200

Mas para isso, seria necessário adicionar o método to_dict na classe Product:
class Product(db.Model):

    codigo já existente

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,  
            'price': self.price,
            'description': self.description
        }  
'''

# Outra maneira de fazer essa função seria:
# @app.route('/api/products', methods=['GET'])
# def get_products():
#       products = Product.query.all()
#       # aqui usamos um loop for para construir a lista de produtos
#       product_list = []
#       for product in products:
#            product_list.append({
#                'id': product.id,
#                'name': product.name,
#                'price': product.price,
#                'description': product.description
#            })
#       return jsonify(product_list), 200



# definir uma rota raiz (página inicial) e a função que será executada quando um usuário requisistar

#checkout
@application.route('/api/cart/checkout', methods=['POST'])
@login_required  # Protege a rota para que apenas usuários autenticados possam fazer checkout
def checkout():
    # Função para finalizar a compra e limpar o carrinho do usuário
    cart_items = cartItem.query.filter_by(user_id=current_user.id).all()
    if not cart_items:
        return jsonify({'message': 'Cart is empty'}), 400
    
    # Aqui você pode adicionar lógica para processar o pagamento, enviar confirmação, etc.
    
    # Limpar o carrinho após o checkout
    for item in cart_items:
        db.session.delete(item)
    db.session.commit()
    
    return jsonify({'message': 'Checkout successful, cart cleared'}), 200



@application.route('/api/cart/add/<int:product_id>', methods=['POST'])
@login_required  # Protege a rota para que apenas usuários autenticados possam adicionar produtos ao carrinho
def add_to_cart(product_id):
    # Função para adicionar um produto ao carrinho do usuário
    # eu preciso do id do produto que quero adicionar ao carrinho e do usuário que está autenticado
    product = Product.query.get(product_id)
    user = User.query.get(current_user.id)  # Obtém o usuário autenticado
    if product and user:
        cart_item = cartItem(user_id=user.id, product_id=product.id)
        db.session.add(cart_item)
        db.session.commit()
        return jsonify({'message': 'Product added to cart successfully'}), 201
    return jsonify({'message': 'Failed to add item to the cart'}), 400

@application.route('/api/cart/remove/<int:product_id>', methods=['DELETE'])
@login_required  # Protege a rota para que apenas usuários autenticados possam remover produtos do carrinho
def remove_from_cart(product_id):
    # Função para remover um produto do carrinho do usuário
    cart_item = cartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if cart_item:
        db.session.delete(cart_item)
        db.session.commit()
        return jsonify({'message': 'Product removed from cart successfully'}), 200
    return jsonify({'message': 'Failed to remove item from the cart'}), 400


@application.route('/api/cart', methods=['GET'])
@login_required  # Protege a rota para que apenas usuários autenticados possam ver o carrinho
def view_cart():
    # Função para ver os produtos no carrinho do usuário
    cart_items = cartItem.query.filter_by(user_id=current_user.id).all()
    products_in_cart = []
    for item in cart_items:
        product = Product.query.get(item.product_id)
        if product:
            products_in_cart.append({
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'description': product.description
            })
    return jsonify(products_in_cart), 200


if __name__ == '__main__':
    # Executar o servidor Flask
    # O parâmetro debug=True ativa o modo de depuração, que reinicia o servidor automaticamente quando há alterações no código
    # utilizado para desenvolvimento, não recomendado para produção
    #application.run(debug=True)
    # Aqui, a porta foi mudada para 8080 e o host para 0.0.0.0
    #application.run(host='0.0.0.0', port=8080)
    # Modelagem:
    # produto: id, name, price, description, quantity
    # construir as rotas do produto:
    # adição, deleção, listar produtos individualmente, listar todos os produtos e atualizar produtos 
    pass