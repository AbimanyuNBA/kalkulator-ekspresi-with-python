import collections
import re

# ==========================================
# 1. STRUKTUR DATA KUSTOM
# ==========================================
class Stack:
    """Implementasi Stack menggunakan list."""
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError("Pop dari stack kosong")
        return self.items.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self.items[-1]

    def is_empty(self):
        return len(self.items) == 0

    def __len__(self):
        return len(self.items)


class Queue:
    """Implementasi Queue menggunakan collections.deque."""
    def __init__(self):
        self.items = collections.deque()

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        if self.is_empty():
            raise IndexError("Dequeue dari queue kosong")
        return self.items.popleft()

    def is_empty(self):
        return len(self.items) == 0

    def __len__(self):
        return len(self.items)

# ==========================================
# KONFIGURASI PRESEDENSI & ASOSIATIVITAS
# ==========================================
PRECEDENCE = {
    '+': 1, '-': 1,
    '*': 2, '/': 2,
    '^': 3
}

ASSOCIATIVITY = {
    '+': 'L', '-': 'L',
    '*': 'L', '/': 'L',
    '^': 'R'
}

# ==========================================
# 2. TOKENIZER
# ==========================================
def is_number(s):
    """Mengecek apakah string bisa diubah menjadi float."""
    try:
        float(s)
        return True
    except ValueError:
        return False

def tokenize(expression):
    """Memecah ekspresi infix menjadi token."""
    # Regex menangkap desimal, angka, operator, kurung, dan karakter tak terduga (tanpa spasi)
    raw_tokens = re.findall(r'\d+\.\d+|\d+|[+\-*/^()]|\S', expression)
    tokens = Queue()
    
    for t in raw_tokens:
        if is_number(t):
            tokens.enqueue(t)
        elif t in PRECEDENCE or t in '()':
            tokens.enqueue(t)
        else:
            raise ValueError(f"Token tidak valid: {t}")
            
    return tokens

# ==========================================
# 3. INFIX KE POSTFIX (SHUNTING YARD)
# ==========================================
def infix_to_postfix(token_queue):
    """Mengubah antrean token Infix menjadi antrean token Postfix."""
    op_stack = Stack()
    output_queue = Queue()

    while not token_queue.is_empty():
        token = token_queue.dequeue()

        if is_number(token):
            output_queue.enqueue(token)
        elif token in PRECEDENCE:
            while (not op_stack.is_empty() and op_stack.peek() != '('):
                top_op = op_stack.peek()
                # Cek aturan presedensi dan asosiativitas
                if (PRECEDENCE[top_op] > PRECEDENCE[token]) or \
                   (PRECEDENCE[top_op] == PRECEDENCE[token] and ASSOCIATIVITY[token] == 'L'):
                    output_queue.enqueue(op_stack.pop())
                else:
                    break
            op_stack.push(token)
        elif token == '(':
            op_stack.push(token)
        elif token == ')':
            found_left_paren = False
            while not op_stack.is_empty():
                top_op = op_stack.pop()
                if top_op == '(':
                    found_left_paren = True
                    break
                else:
                    output_queue.enqueue(top_op)
            if not found_left_paren:
                raise ValueError("Kurung tidak seimbang: kurung tutup kelebihan.")

    # Pop sisa operator di stack
    while not op_stack.is_empty():
        top_op = op_stack.pop()
        if top_op == '(':
            raise ValueError("Kurung tidak seimbang: kurung buka tidak ditutup.")
        output_queue.enqueue(top_op)

    return output_queue

# ==========================================
# 4. EVALUASI POSTFIX
# ==========================================
def evaluate_postfix(postfix_queue):
    """Mengevaluasi ekspresi postfix menjadi hasil akhir (float)."""
    stack = Stack()

    while not postfix_queue.is_empty():
        token = postfix_queue.dequeue()

        if is_number(token):
            stack.push(float(token))
        elif token in PRECEDENCE:
            if len(stack) < 2:
                raise ValueError("Format ekspresi tidak valid (kekurangan operand).")
            
            b = stack.pop()
            a = stack.pop()

            if token == '+': stack.push(a + b)
            elif token == '-': stack.push(a - b)
            elif token == '*': stack.push(a * b)
            elif token == '/':
                if b == 0:
                    raise ZeroDivisionError("Pembagian dengan nol.")
                stack.push(a / b)
            elif token == '^':
                stack.push(a ** b)

    if len(stack) != 1:
        raise ValueError("Format ekspresi tidak valid (kelebihan operand).")

    return stack.pop()

# ==========================================
# 5. ENGINE UTAMA & PENANGANAN ERROR
# ==========================================
def calculate(expression):
    """Mengeksekusi proses utuh dari tokenisasi hingga evaluasi."""
    try:
        tokens = tokenize(expression)
        postfix = infix_to_postfix(tokens)
        result = evaluate_postfix(postfix)
        return float(result)
    except Exception as e:
        return f"ERROR: {str(e)}"

# ==========================================
# 6. PEMROSES BATCH
# ==========================================
def process_batch(expr_queue):
    """Memproses banyak ekspresi secara berurutan (FIFO)."""
    results = []
    while not expr_queue.is_empty():
        expr = expr_queue.dequeue()
        res = calculate(expr)
        results.append((expr, res))
    return results

# ==========================================
# GLOBAL STATE (RIWAYAT & UNDO)
# ==========================================
history_stack = Stack()

def save_to_history(expr, result):
    if not str(result).startswith("ERROR"):
        history_stack.push((expr, result))

# ==========================================
# PENGUJIAN (TEST CASES)
# ==========================================
def run_tests():
    print("--- MENJALANKAN TEST CASES ---")
    test_cases = [
        ("3 + 4 * 2", 11.0, "presedensi *"),
        ("( 3 + 4 ) * 2", 14.0, "kurung"),
        ("2 ^ 3 ^ 2", 512.0, "asosiatif kanan"),
        ("3.5 * 2 + 1", 8.0, "bilangan desimal"),
        ("100 / ( 2 + 3 )", 20.0, "kurung + bagi"),
        ("10 / ( 5 - 5 )", "ERROR", "pembagian nol"),
        ("( 1 + 2", "ERROR", "kurung tak seimbang"),
        ("3 $ 4", "ERROR", "token tidak valid")
    ]

    for expr, expected, note in test_cases:
        res = calculate(expr)
        # Pengecekan status untuk tampilan
        is_pass = False
        if expected == "ERROR" and str(res).startswith("ERROR"):
            is_pass = True
        elif res == expected:
            is_pass = True
        
        status = "PASS" if is_pass else "FAIL"
        print(f"[{status}] Input: {expr:<15} | Output: {res:<25} | Catatan: {note}")
    print("------------------------------\n")

# ==========================================
# 8. PROGRAM UTAMA (MENU INTERAKTIF)
# ==========================================
def main_menu():
    while True:
        print("\n=== KALKULATOR SHUNTING YARD ===")
        print("a. Hitung satu ekspresi")
        print("b. Proses batch (antrean)")
        print("c. Tampilkan riwayat")
        print("d. Undo")
        print("e. Keluar")
        
        pilihan = input("Pilih menu (a-e): ").strip().lower()

        if pilihan == 'a':
            expr = input("Masukkan ekspresi infix: ")
            res = calculate(expr)
            print(f"Hasil: {res}")
            save_to_history(expr, res)

        elif pilihan == 'b':
            batch_q = Queue()
            print("Masukkan ekspresi satu per satu (ketik 'selesai' untuk mulai memproses):")
            while True:
                expr = input("> ")
                if expr.lower() == 'selesai': break
                if expr.strip(): batch_q.enqueue(expr)
            
            print("\nMemproses Batch...")
            hasil_batch = process_batch(batch_q)
            for expr, res in hasil_batch:
                print(f"Ekspresi: {expr} -> Hasil: {res}")
                save_to_history(expr, res)

        elif pilihan == 'c':
            if history_stack.is_empty():
                print("Riwayat kosong.")
            else:
                print("--- Riwayat (Top = Terbaru) ---")
                for i, (expr, res) in enumerate(reversed(history_stack.items)):
                    print(f"{i+1}. {expr} = {res}")

        elif pilihan == 'd':
            if history_stack.is_empty():
                print("Tidak ada yang bisa di-undo.")
            else:
                dibatal = history_stack.pop()
                print(f"Membatalkan (Undo) hasil terakhir: {dibatal[0]} = {dibatal[1]}")
                if not history_stack.is_empty():
                    terakhir = history_stack.peek()
                    print(f"Hasil saat ini mundur ke: {terakhir[0]} = {terakhir[1]}")
                else:
                    print("Status: Riwayat kini kosong.")

        elif pilihan == 'e':
            print("Keluar dari program. Terima kasih!")
            break
        else:
            print("Pilihan tidak valid.")

if __name__ == '__main__':
    run_tests()
    main_menu()