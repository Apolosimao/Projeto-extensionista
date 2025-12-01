import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from datetime import datetime


# ======================================
# CONEXÃO BANCO
# ======================================
conexao = mysql.connector.connect(
    host="localhost",
    user="root",
    password="*****"
)

cursor = conexao.cursor()

cursor.execute("CREATE DATABASE IF NOT EXISTS fiadodb")
cursor.execute("USE fiadodb")

cursor.execute("""
CREATE TABLE IF NOT EXISTS devedores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100),
    valor DECIMAL(10,2),
    data_fiado DATE,
    observacao TEXT,
    pago BOOLEAN DEFAULT 0
)
""")


# ======================================
# JANELA PRINCIPAL (CRIA ANTES DAS FUNÇÕES)
# ======================================

janela = tk.Tk()
janela.title("Sistema de Fiado")
janela.geometry("600x500")


# CAMPOS DE CADASTRO
frame = tk.Frame(janela)
frame.pack(pady=10)

tk.Label(frame, text="Nome:").grid(row=0, column=0)
entry_nome = tk.Entry(frame, width=30)
entry_nome.grid(row=0, column=1)

tk.Label(frame, text="Valor:").grid(row=1, column=0)
entry_valor = tk.Entry(frame, width=30)
entry_valor.grid(row=1, column=1)

tk.Label(frame, text="Observação:").grid(row=2, column=0)
entry_obs = tk.Entry(frame, width=30)
entry_obs.grid(row=2, column=1)

tk.Button(frame, text="Cadastrar", command=lambda: cadastrar(), bg="#4CAF50", fg="white").grid(row=3, column=0, columnspan=2, pady=10)


# TABELA
colunas = ("ID", "Nome", "Valor", "Data", "Obs", "Pago")
tabela = ttk.Treeview(janela, columns=colunas, show="headings")

for coluna in colunas:
    tabela.heading(coluna, text=coluna)

tabela.pack(fill="both", expand=True)


def cadastrar():
    nome = entry_nome.get()
    valor = entry_valor.get()
    obs = entry_obs.get()

    if nome == "" or valor == "":
        messagebox.showerror("Erro", "Preencha nome e valor.")
        return

    comando = "INSERT INTO devedores (nome, valor, data_fiado, observacao) VALUES (%s, %s, %s, %s)"
    dados = (nome, float(valor), datetime.now().date(), obs)

    cursor.execute(comando, dados)
    conexao.commit()

    messagebox.showinfo("Sucesso", "Cadastro realizado!")
    entry_nome.delete(0, tk.END)
    entry_valor.delete(0, tk.END)
    entry_obs.delete(0, tk.END)

    listar()


def listar():
    for item in tabela.get_children():
        tabela.delete(item)

    cursor.execute("SELECT * FROM devedores WHERE pago = 0")
    resultados = cursor.fetchall()

    for linha in resultados:
        tabela.insert("", "end", values=linha)


def quitar():
    selecionado = tabela.focus()
    if not selecionado:
        messagebox.showwarning("Aviso", "Selecione um devedor.")
        return

    valores = tabela.item(selecionado, "values")
    id_dev = valores[0]

    cursor.execute("UPDATE devedores SET pago = 1 WHERE id = %s", (id_dev,))
    conexao.commit()

    messagebox.showinfo("Sucesso", "Dívida quitada!")
    listar()


def deletar():
    selecionado = tabela.focus()
    if not selecionado:
        messagebox.showwarning("Aviso", "Selecione um registro.")
        return

    valores = tabela.item(selecionado, "values")
    id_dev = valores[0]

    if messagebox.askyesno("Confirmar", f"Excluir registro ID {id_dev}?"):
        cursor.execute("DELETE FROM devedores WHERE id = %s", (id_dev,))
        conexao.commit()
        listar()


def aplicar_juros():
    cursor.execute("SELECT id, valor, data_fiado FROM devedores WHERE pago = 0")
    resultados = cursor.fetchall()

    aplicou = False

    for id_dev, valor, data in resultados:
        dias = (datetime.now().date() - data).days

        if dias > 30:
            novo_valor = valor * 1.10
            cursor.execute("UPDATE devedores SET valor = %s WHERE id = %s", (novo_valor, id_dev))
            conexao.commit()
            aplicou = True

    if aplicou:
        messagebox.showinfo("Juros", "Juros aplicados!")
    else:
        messagebox.showinfo("Juros", "Nenhum devedor com 30+ dias.")

    listar()


# BOTÕES
frame_btn = tk.Frame(janela)
frame_btn.pack(pady=10)

tk.Button(frame_btn, text="Quitar dívida", command=quitar, bg="#2196F3", fg="white").grid(row=0, column=0, padx=5)
tk.Button(frame_btn, text="Deletar", command=deletar, bg="#f44336", fg="white").grid(row=0, column=1, padx=5)
tk.Button(frame_btn, text="Aplicar juros", command=aplicar_juros, bg="#FF9800", fg="white").grid(row=0, column=2, padx=5)


listar()
janela.mainloop()

cursor.close()
conexao.close()
