# main.py
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

# 과제 1. 메모 등록 API 만들기
class Memo(BaseModel):
    title: str  # 제목(필수)
    content: str # 내용(필수)
    is_important: Optional[bool] = None # 중요여부(선택)

# 과제 2. 회원가입 API
class UserSignup(BaseModel):
    username: str   # 사용자이름(필수)
    email: str  # 사용자이메일(필수)
    password: str   # 비밀번호(필수)
    age: int    # 나이(필수)
    marketing_agree: Optional[bool] = False  # 마케팅 수신동의 여부(선택)

# 과제 3. 쇼핑몰 주문 금액 계산 API
class Order(BaseModel):
    product_name: str   # 상품명(필수)
    price: float    # 가격(필수)
    quantity: int   # 수량(필수)
    coupon_code: Optional[str] = None    # 쿠폰코드(선택)
    
# 과제 4. 메모 수정 API(경로 매개변수 + 요청 바디)
class MemoUpdate(BaseModel):
    title: str  # 제목(필수)
    content: str # 내용(필수)
    is_important: Optional[bool] = None # 중요여부(선택)

# 과제 5. 할 일(To-Do) 관리 API - 등록/목록/ 상세 조회
class Todo(BaseModel):
    task: str   # 할 일(필수)
    priority: Optional[int] = 3   # 중요도(선택)
    done: Optional[bool] = False    # 완료여부(선택)

todo_db = []

@app.post("/memos/")
def create_memo(memo: Memo):
    return {"memo": memo.model_dump()}

@app.post("/users/signup")
def users_signup(user: UserSignup):
    return {"message": f"{user.username}님, 가입을 환영합니다!", "user": {"username": user.username, "email": user.email, "age": user.age, "marketing_agree": user.marketing_agree}}

@app.post("/orders/")
def take_order(order: Order):
    total_price = order.price * order.quantity
    discount = total_price * 0.1 if order.coupon_code == "WELCOME10" else 0
    final_price = total_price - discount
    
    return {"product_name": order.product_name, "quantity": order.quantity, "total_price": total_price, "discount": discount, "final_price": final_price}

@app.put("/memos/{memo_id}")
def update_memo(memo_id: int, memo: MemoUpdate):
    return {"memo_id": memo_id, "updated_memo": memo.model_dump()}
    
@app.post("/todos/")
def add_todo(todo: Todo):
    todo_db.append(todo)
    return {"todo_id": len(todo_db) - 1, "todo": todo.model_dump()}

@app.get("/todos/")
def read_todos(skip: int = 0, limit: int = 10):
    todos = [t for t in todo_db if t is not None]
    return {"total": len(todos), "todos": todos[skip:skip+limit]}

# --------------------------------
from fastapi.templating import Jinja2Templates

from fastapi import Request

templates = Jinja2Templates(directory="templates")

# 도전과제 (할 일 목록 화면)
@app.get('/todos/page')
async def about(request : Request):
    return templates.TemplateResponse(request, 'todo.html', {"todos": [t for t in todo_db if t is not None]})
# --------------------------------

@app.get("/todos/{todo_id}")
def get_todo_detail(todo_id: int):
    if not (0 <= todo_id < len(todo_db)) or todo_db[todo_id] is None:
        return {"error": f"{todo_id}번 할 일이 없습니다."}
    return {"todo_id": todo_id, "todo": todo_db[todo_id]}

# 도전과제 (할 일 수정)
@app.put("/todos/{todo_id}")
def edit_todo(todo_id: int, todo: Todo):
    if not (0 <= todo_id < len(todo_db)) or todo_db[todo_id] is None:
            return {"error": f"{todo_id}번 할 일이 없습니다."}
    else:
        todo_db[todo_id] = todo
        return {"message": f"{todo_id}번 할 일을 수정했습니다!", "todo": todo_db[todo_id]}

# 도전과제 (할 일 삭제)
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    if not (0 <= todo_id < len(todo_db)) or todo_db[todo_id] is None:
            return {"error": f"{todo_id}번 할 일이 없습니다."}
    else:
        todo_db[todo_id] = None
        return {"message": f"{todo_id}번 할 일을 삭제했습니다!"}



# 실행: uvicorn main:app --reload