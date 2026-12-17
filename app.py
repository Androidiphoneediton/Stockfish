import os,shutil,chess,chess.pgn,chess.engine
from flask import Flask,request,jsonify
app=Flask(__name__)
eng=chess.engine.SimpleEngine.popen_uci(shutil.which("stockfish") or "/usr/games/stockfish")
eng.configure({"Threads":max(1,os.cpu_count() or 2),"Hash":512,"UCI_LimitStrength":False})
def pgn(h):
 if not h: return ""
 g=chess.pgn.Game();n,b=g,chess.Board()
 for u in h: m=chess.Move.from_uci(u);n=n.add_variation(m);b.push(m)
 txt=g.accept(chess.pgn.StringExporter(headers=False,variations=False,comments=False)).strip()
 return txt if b.is_game_over() else txt.rsplit(" ",1)[0] if txt.endswith("*") else txt
@app.route("/")
def idx(): return open("ui.html").read()
@app.route("/analyze",methods=["POST"])
def anz():
 d=request.json;h=list(d.get("history",[]));u=d.get("move");b=chess.Board();cap=False
 for x in h: b.push(chess.Move.from_uci(x))
 if u:
  m=chess.Move.from_uci(u+"q") if chess.Move.from_uci(u+"q") in b.legal_moves else chess.Move.from_uci(u)
  if m not in b.legal_moves: return jsonify({"err":"Illegal move"})
  cap=b.is_capture(m);b.push(m);h.append(m.uci())
 chk=chess.square_name(b.king(b.turn)) if b.is_check() else None
 leg=[m.uci() for m in b.legal_moves]
 if b.is_game_over():
  return jsonify({"fen":b.fen(),"h":h,"top":None,"over":True,"ev":"Mate" if b.is_checkmate() else "0.0","st":f"Game Over ({b.result()}) — Frozen for PGN","pgn":pgn(h),"leg":[],"chk":chk,"cap":cap})
 hi=eng.analyse(b,chess.engine.Limit(time=0.22));sc=hi["score"].white()
 ev=f"#{sc.mate()}" if sc.is_mate() else f"{sc.score()/100:+.2f}"
 turn="White to move" if b.turn else "Black to move"
 return jsonify({"fen":b.fen(),"h":h,"top":hi["pv"][0].uci(),"over":False,"ev":ev,"st":turn,"pgn":pgn(h),"leg":leg,"chk":chk,"cap":cap})
app.run(host="0.0.0.0",port=5000)