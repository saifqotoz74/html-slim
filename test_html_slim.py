import unittest
import html_slim as h

PAGE = """<html><head><title>x</title><style>.a{color:red}</style><script>var x=1;</script></head>
<body class="a b c" data-x="1"><!-- c --><div class="wrap"><h1 class="t">Shop</h1>
<p>Buy   <b>now</b>, it's &amp; cheap.</p>
<a class="btn" href="/cart" data-track="9">Cart (2)</a>
<button class="x y" onclick="f()">Add to cart</button>
<input type="text" name="q" placeholder="Search" class="s"><input type="hidden" name="csrf" value="zzz">
<img src="a.png" alt="Logo"><svg><path d="M0"/></svg>
<div style="display: none">secret</div><span hidden>also secret</span>
<ul><li>One</li><li>Two</li></ul>
<table><tr><th>Name</th><th>Price</th></tr><tr><td>Pen</td><td>$2</td></tr></table>
</div></body></html>"""


class T(unittest.TestCase):
    def setUp(self):
        self.o = h.slim(PAGE)

    def test_keeps_content(self):
        for s in ["# Shop", "Buy now , it's & cheap.".replace(" ,", ","), "[Cart (2)](/cart)", "[button: Add to cart]", "[input text name=q 'Search']", "[img: Logo]", "- One", "- Two", "| Name | Price |", "| Pen | $2 |"]:
            self.assertIn(s, self.o, s)

    def test_drops_noise(self):
        for s in ["var x", "color:red", "secret", "also secret", "csrf", "class=", "data-track", "onclick", "M0"]:
            self.assertNotIn(s, self.o, s)

    def test_smaller(self):
        self.assertLess(len(self.o), len(PAGE) / 2)

    def test_sloppy_html(self):
        o = h.slim("<p>one<p>two <div>three</span></div><script>if(a<b){}</script>after")
        self.assertIn("one", o); self.assertIn("three", o); self.assertIn("after", o); self.assertNotIn("a<b", o)

    def test_nested_hidden_resumes(self):
        o = h.slim('<div>a<div hidden>b<div>c</div>d</div>e</div>')
        self.assertEqual(o.split(), ["a", "e"])


if __name__ == "__main__":
    unittest.main()
