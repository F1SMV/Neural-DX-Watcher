"""v14.3 — Tests du lecteur de lignes du DX Cluster (_socket_readline).

La fonction est extraite de webapp.py par analyse syntaxique : le test
n'importe pas l'application Flask (pas de threads, pas de réseau réel).
Lancer : python3 -m unittest test_socket_readline -v
"""
import ast
import socket
import unittest
import weakref
from pathlib import Path

_SRC = Path(__file__).with_name("webapp.py").read_text(encoding="utf-8")
_TREE = ast.parse(_SRC)
_WANTED = {"_socket_readline", "_SOCK_RX_BUFS", "_SOCK_RX_MAX"}
_nodes = []
for node in _TREE.body:
    if isinstance(node, ast.FunctionDef) and node.name in _WANTED:
        _nodes.append(node)
    elif isinstance(node, ast.Assign) and any(
        isinstance(t, ast.Name) and t.id in _WANTED for t in node.targets
    ):
        _nodes.append(node)
_NS = {"weakref": weakref, "socket": socket}
exec(compile(ast.Module(body=_nodes, type_ignores=[]), "webapp.py", "exec"), _NS)
readline = _NS["_socket_readline"]


def _spot(i):
    return f"DX de F4ABC:     14074.0  K{i}XYZ        FT8 -12 dB             0812Z\r\n"


class TestSocketReadline(unittest.TestCase):
    def setUp(self):
        self.a, self.b = socket.socketpair()

    def tearDown(self):
        self.a.close()
        self.b.close()

    def _read_all(self, timeout=0.3):
        got = []
        while True:
            try:
                got.append(readline(self.b, timeout=timeout))
            except socket.timeout:
                return got

    def test_rafale_dans_un_seul_paquet(self):
        """10 spots envoyés d'un coup : les 10 sont lus (avant : 1 seul)."""
        self.a.sendall("".join(_spot(i) for i in range(10)).encode())
        got = self._read_all()
        self.assertEqual(len(got), 10)
        self.assertEqual([g.split()[4] for g in got], [f"K{i}XYZ" for i in range(10)])

    def test_ligne_coupee_entre_deux_paquets(self):
        """Une ligne coupée en deux paquets est reconstituée."""
        line = _spot(1).encode()
        self.a.sendall(line[:20])
        with self.assertRaises(socket.timeout):
            readline(self.b, timeout=0.2)  # moitié reçue, pas encore de fin de ligne
        self.a.sendall(line[20:])
        self.assertEqual(readline(self.b, timeout=0.5), _spot(1).strip())

    def test_fin_de_paquet_partielle_conservee(self):
        """Paquet = 1 ligne complète + début de la suivante."""
        l1, l2 = _spot(1).encode(), _spot(2).encode()
        self.a.sendall(l1 + l2[:15])
        self.assertEqual(readline(self.b, timeout=0.5), _spot(1).strip())
        self.a.sendall(l2[15:])
        self.assertEqual(readline(self.b, timeout=0.5), _spot(2).strip())

    def test_fermeture_connexion(self):
        """Connexion fermée : EOFError, comme avant."""
        self.a.close()
        with self.assertRaises(EOFError):
            readline(self.b, timeout=0.5)

    def test_tampons_independants_par_socket(self):
        """Deux connexions ne mélangent pas leurs données."""
        c, d = socket.socketpair()
        try:
            self.a.sendall(_spot(1).encode() + _spot(2).encode())
            c.sendall(_spot(9).encode())
            self.assertIn("K1XYZ", readline(self.b, timeout=0.5))
            self.assertIn("K9XYZ", readline(d, timeout=0.5))
            self.assertIn("K2XYZ", readline(self.b, timeout=0.5))
        finally:
            c.close()
            d.close()


if __name__ == "__main__":
    unittest.main()
