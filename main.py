from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

users = {
         "moin" :{"pin" :1234, "balance" :5000},
         "minhal" :{"pin" :1111, "balance" :3000},
         "Raza"   :{"pin" :2222, "balance" :10000}
}

@app.get("/")
def read_root():
    return {"message": "Bank API running"}


@app.get("/accounts")
def get_accounts():
    return users


@app.post("/authenticate")
def authenticate_user(name: str, pin_number: int):
    user = users.get(name)
    if not user or user["pin"] != pin_number:
        raise HTTPException(status_code=401, detail={"error": "Invalid Credentials"})
    return {"name": name, "balance": user["balance"]}


@app.post("/deposit")
def deposit_money(name: str, amount: float):
    user = users.get(name)
    if not user:
        raise HTTPException(status_code=404, detail={"error": "User not found"})
    if amount <= 0:
        raise HTTPException(status_code=400, detail={"error": "Amount must be positive"})

    user["balance"] += amount
    return {"name": name, "new_balance": user["balance"]}


@app.post("/bank-transfer")
def bank_transfer(sender_name: str, sender_pin: int, recipient_name: str, amount: float):
    sender = users.get(sender_name)
    recipient = users.get(recipient_name)

    if not sender or sender["pin"] != sender_pin:
        raise HTTPException(status_code=401, detail={"error": "Invalid Sender Credentials"})

    if not recipient:
        raise HTTPException(status_code=404, detail={"error": "Recipient not found"})

    if sender_name == recipient_name:
        raise HTTPException(status_code=400, detail={"error": "Sender and recipient cannot be the same"})

    if amount <= 0:
        raise HTTPException(status_code=400, detail={"error": "Amount must be positive"})

    if sender["balance"] < amount:
        raise HTTPException(status_code=400, detail={"error": "Insufficient balance"})

    sender["balance"] -= amount
    recipient["balance"] += amount

    return {
        "message": "Transfer successful",
        "sender": {"name": sender_name, "new_balance": sender["balance"]},
        "recipient": {"name": recipient_name, "new_balance": recipient["balance"]}
    }
