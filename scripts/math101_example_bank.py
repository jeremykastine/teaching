#!/usr/bin/env python3
"""Author five varied, fully worked companions for each MATH 101 test type.

Run from the repository root after editing parameters: python scripts/math101_example_bank.py
The first existing planned-example reference is retained. Generated examples and their
coverage notes are saved in planning-questions.json, the review builder's maintained input.
SymPy checks exact algebra during generation; SVGs use the same numerical functions.
"""
from pathlib import Path
from html import escape
import json, math, re
import sympy as s
x=s.Symbol('x',real=True); a,h=s.symbols('a h',real=True)
BANK={}; checks=0; graph_id=0

def tex(v):
 value=s.Rational(str(v)).limit_denominator(1000000) if isinstance(v,float) else s.sympify(v)
 return s.latex(value,ln_notation=True)
def math_text(v):return '\\('+escape(str(v))+'\\)'
def rich(v):return re.sub(r'`([^`]+)`',lambda m:math_text(m[1]),str(v).replace("\\'","'"))
def P(v):return '<p>'+rich(v)+'</p>'
def add(key,q,*steps,coverage=''):
 assert len(steps)>=2,(key,q)
 BANK.setdefault(key,[]).append({'question_html':rich(q),'solution_html':''.join(P(v) for v in steps),'coverage':coverage})
def eq(left,right):
 global checks
 assert s.simplify(left-right)==0,(left,right)
 checks+=1

def graph(paths=(),curves=(),markers=(),bounds=(-5,5,-5,5),label='Coordinate graph',closed=True,open_indices=()):
 global graph_id
 graph_id+=1;gid=fr'bank-graph-{graph_id}'
 xmin,xmax,ymin,ymax=map(float,bounds)
 px=lambda v:45+400*(float(v)-xmin)/(xmax-xmin)
 py=lambda v:285-255*(float(v)-ymin)/(ymax-ymin)
 parts=[fr'<svg class="lecture-graph" viewBox="0 0 480 320" role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>',fr'<defs><clipPath id="{gid}"><rect x="45" y="30" width="400" height="255"/></clipPath></defs>']
 stepx=max(1,math.ceil((xmax-xmin)/10));stepy=max(1,math.ceil((ymax-ymin)/10))
 for v in range(math.ceil(xmin),math.floor(xmax)+1,stepx):
  parts.append(fr'<path class="grid" d="M{px(v):.2f} 30V285"/><text x="{px(v):.2f}" y="303" text-anchor="middle">{v}</text>')
 for v in range(math.ceil(ymin),math.floor(ymax)+1,stepy):
  parts.append(fr'<path class="grid" d="M45 {py(v):.2f}H445"/><text x="38" y="{py(v)+4:.2f}" text-anchor="end">{v}</text>')
 if xmin<=0<=xmax:parts.append(fr'<path class="axis" d="M{px(0):.2f} 30V285"/>')
 if ymin<=0<=ymax:parts.append(fr'<path class="axis" d="M45 {py(0):.2f}H445"/>')
 parts.append('<text x="457" y="303">x</text><text x="28" y="18">y</text>')
 colors=['#13658a','#a43b18','#6f358fr','#267336']
 parts.append(fr'<g clip-path="url(#{gid})">')
 for i,pts in enumerate(paths):
  d='M'+' L'.join(fr'{px(u):.2f},{py(v):.2f}' for u,v in pts)
  parts.append(fr'<path d="{d}" fill="none" style="stroke:{colors[i%4]};stroke-width:2.3"/>')
 for i,(fn,letter) in enumerate(curves):
  segments=[];current=[]
  for j in range(401):
   u=xmin+(xmax-xmin)*j/400
   try:v=float(fn(u))
   except (ValueError,ZeroDivisionError,OverflowError):v=float('nan')
   if not math.isfinite(v) or abs(v)>100*(ymax-ymin):
    if current:segments.append(current);current=[]
    continue
   current.append((u,v))
  if current:segments.append(current)
  for pts in segments:
   d='M'+' L'.join(fr'{px(u):.2f},{py(v):.2f}' for u,v in pts)
   parts.append(fr'<path d="{d}" fill="none" style="stroke:{colors[i%4]};stroke-width:2.3"/>')
  if letter:
   # Label near a visible point away from the common intercept.
   candidates=[xmin+(xmax-xmin)*v for v in [.88,.12,.72,.28,.6]]
   for u in candidates:
    try:v=fn(u)
    except (ValueError,ZeroDivisionError):continue
    if ymin+.1*(ymax-ymin)<v<ymax-.1*(ymax-ymin):
     parts.append(fr'<text x="{px(u)+5:.2f}" y="{py(v)-6:.2f}" style="fill:{colors[i%4]};font:13px Arial">{letter}</text>');break
 parts.append('</g>')
 for i,(u,v) in enumerate(markers):
  parts.append(fr'<circle cx="{px(u):.2f}" cy="{py(v):.2f}" r="4" style="fill:{"white" if i in open_indices else "#243749"};stroke:#243749;stroke-width:1.5"/>')
  parts.append(fr'<text x="{px(u)+6:.2f}" y="{py(v)-8:.2f}">({escape(str(u))}, {escape(str(v))})</text>')
 return ''.join(parts)+'</svg>'

def point_graph(pts,**kw):
 xs=[float(p[0]) for p in pts];ys=[float(p[1]) for p in pts]
 return graph(paths=[pts],markers=pts,bounds=(min(xs)-1,max(xs)+1,min(ys)-1,max(ys)+1),**kw)

def division(Pn,Dn):
 Q,R=s.div(Pn,Dn,x);eq(Pn,s.expand(Dn*Q+R))
 current=s.expand(Pn);steps=[]
 while s.degree(current,x)>=s.degree(Dn,x):
  term=s.LC(s.Poly(current,x))/s.LC(s.Poly(Dn,x))*x**(s.degree(current,x)-s.degree(Dn,x))
  nxt=s.expand(current-term*Dn)
  steps.append(fr'Divide the leading terms to get `{tex(term)}`. Multiply the divisor by this term and subtract: the remaining polynomial is `{tex(nxt)}`.')
  current=nxt
  if current==0:break
 return Q,R,steps

def quadratic_work(F):
 """Explain the actual formula substitution, rather than just naming a solver."""
 A,B,C=s.Poly(F,x).all_coeffs();D=s.simplify(B*B-4*A*C)
 text=fr'The signed coefficients are `a={tex(A)},b={tex(B)},c={tex(C)}`, giving `D=({tex(B)})^2-4({tex(A)})({tex(C)})={tex(D)}`. '
 if D<0:return text+'This negative discriminant gives no real roots.'
 return text+fr'The quadratic formula gives `x=\frac{{{tex(-B)}\pm\sqrt{{{tex(D)}}}}}{{{tex(2*A)}}}`; evaluate both signs, retaining one distinct root if D is zero.'

# Polynomial expressions: sign changes, missing powers, cancellation, and nonmonic products.
for A,B in [(3*x**3-2*x+5,x**3+4*x**2-7),(2*x**4-x**2-3, -x**3+2*x-5),(-x**4+4*x**2+1,2*x**4-3*x**2+x),(x**2+3*x-2,x**2-2*x+4),(5*x**3-x**2+2,3*x**3+2*x**2-4*x+2)]:
 result=s.expand(A-B);eq(result,A-B)
 add('subtract-an-entire-polynomial',fr'Simplify `({tex(A)})-({tex(B)})` and write descending powers.',fr'Distribute -1 to every term of the second polynomial, giving `({tex(A)})+({tex(s.expand(-B))})`.',fr'Collect equal powers and add their signed coefficients: `{tex(result)}`. Terms whose coefficient becomes zero disappear.',coverage='Missing powers, mixed signs, and cancellation of leading or constant terms.')
for A,B in [(x+2,x+5),(2*x-1,x+3),(-x+4,3*x-2),(3*x-2,2*x-5),(2*x+3,3*x-4)]:
 terms=[s.expand(u*v) for u in A.as_ordered_terms() for v in B.as_ordered_terms()]
 add('multiply-two-binomials',fr'Expand `({tex(A)})({tex(B)})`.',fr'Multiply every term in the first binomial by both terms in the second. The four products are '+', '.join(math_text(tex(v)) for v in terms)+'.',fr'Combine equal powers to obtain `{tex(s.expand(A*B))}`. Both cross products contribute to the x-coefficient.',coverage='Positive/negative constants and leading coefficients, monic and nonmonic factors.')
for u,v in [(1,3),(2,-3),(-1,4),(3,1),(2,-5)]:
 add('recognize-the-middle-term-of-a-square',fr'Expand `({tex(u*x+v)})^2`.',fr'Use `(A+B)^2=A^2+2AB+B^2` with `A={tex(u*x)}` and `B={v}`. The three contributions are `{tex(u*u*x*x)}`, `{tex(2*u*v*x)}`, and `{v*v}`.',fr'Therefore the expanded quadratic is `{tex(s.expand((u*x+v)**2))}`. The middle sign comes from the product of the two signed terms.',coverage='Both signs of the constant, coefficient 1 and larger, and a negative x-term.')
for A,B in [(x+1,x*x+2*x-3),(2*x-1,x*x+3*x+2),(-x+2,2*x*x-x+1),(3*x+2,x*x-2*x-4),(x-3,2*x*x+3*x-1)]:
 terms=[s.expand(v*B) for v in A.as_ordered_terms()]
 add('distribute-across-a-polynomial-of-higher-degree',fr'Expand `({tex(A)})({tex(B)})`.',fr'Distribute each linear-factor term across the entire trinomial: `({tex(terms[0])})+({tex(terms[1])})`.',fr'Combine the cubic, quadratic, linear, and constant groups to get `{tex(s.expand(A*B))}`. Keep signs on every product.',coverage='Signed leading factors and constants, with cross terms that combine or cancel.')

# Factoring and division.
for g,r1,r2 in [(2,-1,4),(3,-2,-3),(4,1,1),(-2,-1,3),(5,-2,2)]:
 F=g*x*(x-r1)*(x-r2);inner=s.expand((x-r1)*(x-r2));eq(s.expand(F),g*x*inner)
 add('factor-the-gcf-before-other-patterns',fr'Factor `{tex(s.expand(F))}` completely over the reals.',fr'Factor the common monomial `{tex(g*x)}` to get `{tex(g*x)}({tex(inner)})`.',fr'The quadratic has factors `({tex(x-r1)})({tex(x-r2)})`: their constants multiply to `{r1*r2}` and their cross terms add to `{tex(-(r1+r2)*x)}`. Thus the complete factorization is `{tex(g*x)}({tex(x-r1)})({tex(x-r2)})`. Expanding reproduces the original polynomial.',coverage='Positive/negative common factor, same/opposite roots, a repeated root and a difference of squares.')
for A,B in [(2*x+1,x+2),(3*x-2,2*x+1),(2*x-3,3*x-1),(-4*x+1,x-2),(3*x+1,x+1)]:
 F=s.expand(A*B);assert s.polys.polytools.primitive(F,x)[0]==1
 add('factor-a-nonmonic-trinomial',fr'Factor `{tex(F)}`.',fr'Try first terms multiplying to `{tex(s.LC(s.Poly(F,x))*x*x)}` and constants multiplying to `{tex(F.subs(x,0))}`. The proposed factors are `({tex(A)})({tex(B)})`.',fr'Check by multiplying: the cross terms total `{tex(s.expand(A*B).coeff(x)*x)}`, the required middle term. Therefore `{tex(F)}=({tex(A)})({tex(B)})`.',coverage='Different leading-coefficient pairs and all workable constant/middle sign patterns.')
for u,v in [(1,2),(-2,3),(1,1),(-1,4),(2,5)]:
 F=s.expand((x+u)*(x*x-v*v))
 add('factor-a-cubic-by-grouping',fr'Factor `{tex(F)}` into real linear factors.',fr'Group to obtain `x^2({tex(x+u)})-{v*v}({tex(x+u)})`. Both groups contain the same binomial.',fr'Factor that binomial: `({tex(x+u)})(x^2-{v*v})`. Then use the difference of squares, giving `({tex(x+u)})({tex(x-v)})({tex(x+v)})`. Multiplication checks all four original terms.',coverage='Positive/negative common binomial constants and several square factors.')
for d,q,r in [(2*x-1,x*x+2*x-1,3),(3*x+1,2*x*x-x+2,-2),(2*x+3,x*x-2*x+1,1),(4*x-1,x*x+x-2,-3),(3*x-2,x*x-1,2)]:
 F=s.expand(d*q+r);Q,R,steps=division(F,d)
 add('handle-a-nonmonic-linear-divisor',fr'Divide `{tex(F)}` by `{tex(d)}`. Give quotient and remainder.',*steps,fr'The quotient is `{tex(Q)}` and the remainder `{tex(R)}`. The remainder is constant, below the divisor degree. Check: `({tex(d)})({tex(Q)})+({tex(R)})={tex(F)}`.',coverage='Both divisor signs, several nonunit leading coefficients, signed remainders, and missing powers.')

# Quadratics: preserve zero; both square-root signs; nonsquare and negative discriminants.
for A,B in [(2,6),(3,-5),(-2,8),(4,3),(5,-10)]:
 F=A*x*x-B*x;root=s.Rational(B,A);eq(F.subs(x,root),0)
 add('rearrange-and-retain-the-zero-root',fr'Solve `{tex(A*x*x)}={tex(B*x)}` over the reals.',fr'Move all terms to a zero side: `{tex(F)}=0`. Factor out x: `x({tex(A*x-B)})=0`.',fr'Set each factor equal to zero. Thus `x=0` or `x={tex(root)}`. Both satisfy the original equation. Do not divide by x, which would lose the first root.',coverage='Both coefficient signs and integer/fractional nonzero roots, with zero always retained.')
for A,H,V in [(2,-1,4),(3,2,2),(1,-3,5),(4,1,9),(2,0,3)]:
 add('take-both-square-roots',fr'Solve `{A}({tex(x-H)})^2={A*V}` over the reals.',fr'Divide by {A}: `({tex(x-H)})^2={V}`. Take both real square roots to get `{tex(x-H)}=\pm {tex(s.sqrt(V))}`.',fr'Add `{H}` to each branch: `x={tex(H+s.sqrt(V))}` or `x={tex(H-s.sqrt(V))}`. Either shifted square equals {V}, so both check in the original equation.',coverage='Positive, zero, and negative shifts; square and nonsquare positive bounds.')
for A,B,C in [(1,-3,1),(2,1,-2),(3,-2,-2),(2,-4,-1),(-1,2,2)]:
 disc=B*B-4*A*C;assert disc>0 and s.sqrt(disc).is_integer is not True
 roots=[s.simplify((-B+sgn*s.sqrt(disc))/(2*A)) for sgn in [-1,1]]
 for r in roots:eq((A*x*x+B*x+C).subs(x,r),0)
 add('use-the-quadratic-formula-with-a-nonsquare-discriminant',fr'Solve `{tex(A*x*x+B*x+C)}=0` exactly over the reals.',fr'The signed coefficients are `a={A},b={B},c={C}`. Compute `D=({B})^2-4({A})({C})={disc}>0`.',fr'Substitute into the quadratic formula: `x=\frac{{{-B}\pm\sqrt{{{disc}}}}}{{{2*A}}}`. Simplifying gives `x={tex(roots[0])}` or `x={tex(roots[1])}`. The positive nonsquare discriminant gives two distinct irrational real roots.',coverage='Positive/negative a and b, negative c, and radicals with and without square factors.')
for A,B,C in [(1,2,3),(2,-1,1),(3,0,2),(-1,2,-3),(2,4,5)]:
 disc=B*B-4*A*C;assert disc<0
 add('recognize-no-real-solution',fr'Solve `{tex(A*x*x+B*x+C)}=0` over the reals and give its discriminant.',fr'Identify `a={A},b={B},c={C}` and compute `D=({B})^2-4({A})({C})={disc}`.',fr'The discriminant is negative, so its square root has no real value. The quadratic formula therefore gives no real solutions; the real solution set is `\varnothing`.',coverage='Positive and negative leading coefficients, both middle signs, and a missing linear term.')

# Rational Root Theorem and complete cubic solutions.
for variant,(A,C) in enumerate([(1,6),(2,-3),(-3,2),(4,-1),(-2,-2)]):
 F=A*x**3+(0 if variant==2 else 1)*x*x+(0 if variant==3 else -2)*x+C
 ps=s.divisors(abs(C));qs=s.divisors(abs(A));candidates=sorted({s.Rational(sign*p,q) for p in ps for q in qs for sign in [-1,1]})
 add('generate-rational-candidates',fr'List every possible rational zero of `{tex(F)}` without testing which candidates work.',fr'Numerators divide constant `{C}`: positive sizes '+', '.join(map(str,ps))+fr'. Positive denominators divide leading coefficient `{A}`: '+', '.join(map(str,qs))+'. Include both signs of every ratio.',fr'Reduce fractions and remove duplicate values. The candidate set is `\{{'+',\\allowbreak '.join(tex(v) for v in candidates)+r'\}`. The theorem makes no claim that every candidate is a zero.',coverage='Signed leading/constant coefficients, missing powers, fractional candidates and duplicate-ratio removal.')
for r,u,v in [(-1,2,3),(2,-2,1),(-2,-1,4),(1,1,-3),(3,-2,2)]:
 F=s.expand((x-r)*(x-u)*(x-v));D=x-r;Q,Rr,steps=division(F,D)
 add('divide-out-a-given-factor',fr'Given that `{tex(D)}` is a factor, find all real zeros of `{tex(F)}`.',fr'The given factor supplies the root `{r}`. Divide by the whole factor `{tex(D)}`.',*steps,fr'The quadratic quotient `{tex(Q)}` factors as `({tex(x-u)})({tex(x-v)})`. Hence the distinct real zeros are `\{{'+','.join(tex(z) for z in sorted(set([r,u,v])))+r'\}`. A repeated factor still contributes only one distinct zero.',coverage='Positive/negative supplied roots, and quotients with distinct or repeated real factors.')
for den,num,B,C in [(2,1,1,-1),(2,-1,-1,-2),(3,1,-2,-1),(3,-2,1,-1),(2,3,2,-2)]:
 D=den*x-num;Q=x*x+B*x+C;F=s.expand(D*Q);r=s.Rational(num,den);disc=B*B-4*C;assert disc>0
 eq(F.subs(x,r),0);out=[r,(-B-s.sqrt(disc))/2,(-B+s.sqrt(disc))/2]
 add('find-a-fractional-rational-zero',fr'Find all real zeros of `{tex(F)}`.',fr'The Rational Root Theorem permits numerator divisors of `{tex(F.subs(x,0))}` over denominator divisors of `{tex(s.LC(s.Poly(F,x)))}`. Test the candidate `{tex(r)}`: substitution gives zero, so `{tex(D)}` is a factor.',*division(F,D)[2],fr'The quotient is `{tex(Q)}`. Its discriminant is `{disc}`, so solve it by the quadratic formula to get `{tex(out[1])}` and `{tex(out[2])}`. Together with `{tex(r)}`, these are all three real zeros; multiplying `{tex(D)}` by the quotient checks the cubic.',coverage='Positive/negative half and third roots; quotients with small exact real radicals.')
for r,B,C in [(1,1,1),(-1,-1,2),(2,0,1),(-2,2,3),(3,-2,2)]:
 Q=x*x+B*x+C;F=s.expand((x-r)*Q);disc=B*B-4*C;assert disc<0;eq(F.subs(x,r),0)
 add('stop-at-an-irreducible-real-quadratic',fr'Find all real zeros of `{tex(F)}`.',fr'The integer `{r}` is a Rational Root Theorem candidate; substitution gives zero. Divide by `{tex(x-r)}` to obtain `{tex(Q)}` with zero remainder.',*division(F,x-r)[2],fr'The quotient discriminant is `({B})^2-4({C})={disc}<0`. It has no real zeros. Therefore the complete real zero set is `\{{{r}\}}`; do not invent two further real roots.',coverage='Positive/negative integer roots and quadratic quotients with several negative-discriminant patterns.')

# Lines, graphs, exceptional systems, and inequalities.
def line_work(p1,p2):
 m=s.Rational(p2[1]-p1[1],p2[0]-p1[0]);b=p1[1]-m*p1[0];F=m*x+b
 eq(F.subs(x,p1[0]),p1[1]);eq(F.subs(x,p2[0]),p2[1])
 zeros='Every point is an x-intercept.' if F==0 else ('There is no x-intercept.' if m==0 else fr'The x-intercept is `({tex(-b/m)},0)`, found by setting y to zero.')
 return F,[fr'The slope is `m=({p2[1]}-({p1[1]}))/({p2[0]}-({p1[0]}))={tex(m)}`. In `y=mx+b`, substitute `{p1}` to get `b={p1[1]}-({tex(m)})({p1[0]})={tex(b)}`.',fr'The equation is `y={tex(F)}`. The y-intercept is `(0,{tex(b)})`. '+zeros]
for p1,p2 in [((0,-2),(2,4)),((-2,3),(2,1)),((1,-1),(4,-1)),((-1,-3),(3,5)),((2,0),(5,2))]:
 F,steps=line_work(p1,p2)
 add('write-a-line-from-two-points',fr'Find the slope, equation in `y=mx+b` form, and both kinds of intercept of the line through `{p1}` and `{p2}`.',*steps,coverage='Positive, negative, fractional, and zero slopes; zero and nonzero intercepts.')
for b,run,rise in [(-2,2,4),(3,3,-3),(0,2,1),(-1,2,0),(2,4,-2)]:
 F,steps=line_work((0,b),(run,b+rise));fig=graph(curves=[(s.lambdify(x,F,'math'),'')],markers=[(0,b),(run,b+rise)],bounds=(-2,run+2,min(b,b+rise)-2,max(b,b+rise)+2),label='Line with two marked points')
 add('read-an-equation-from-a-supplied-graph',fr'Write the equation of the line shown, in `y=mx+b` form. {fig}',*steps,coverage='A real marked graph with positive, negative, fractional, or zero slope.')
for coeffs,kind in [((1,1,5,2,-1,1),'unique'),((2,1,4,4,2,9),'none'),((1,-2,3,-2,4,-6),'infinite'),((2,3,-1,1,-1,2),'unique'),((3,-1,2,6,-2,4),'infinite')]:
 A,B,C,D,E,F=coeffs;det=A*E-B*D
 q=fr'Solve the system `{tex(A*x+B*s.Symbol("y"))}={C}`, `{tex(D*x+E*s.Symbol("y"))}={F}`. Give the full solution set.'
 elimination=fr'Multiply the first equation by `{D}` and the second by `{A}`, then subtract to eliminate x. This gives `{D*B-A*E}y={D*C-A*F}`.'
 if det:
  X=s.Rational(C*E-B*F,det);Y=s.Rational(A*F-C*D,det)
  eq(A*X+B*Y,C);eq(D*X+E*Y,F)
  steps=[elimination,fr'Solve to get `y={tex(Y)}`. The first original equation becomes `{A}x+({B})({tex(Y)})={C}`, so `x=({C}-({B})({tex(Y)}))/({A})={tex(X)}`. The solution is `({tex(X)},{tex(Y)})`; both original left sides then equal their stated right sides.']
 elif D*C-A*F:
  steps=[elimination,r'The resulting zero left side equals a nonzero constant, a contradiction. The lines are parallel and distinct, so the solution set is `\varnothing`.']
 else:
  steps=[elimination,fr'The equation reduces to `0=0`; the second condition adds nothing new. Let `y=t` for any real t. The first condition gives `x=({C}-({B})t)/({A})`. All pairs `(('+str(C)+'-('+str(B)+')t)/('+str(A)+'),t)` solve the system, so there are infinitely many solutions.']
 add('use-elimination-and-recognize-exceptional-systems',q,*steps,coverage=fr'{kind} solution; eliminate, interpret the reduced equation, and retain both original conditions.')
for lo,hi,A,B,leftclosed,rightclosed in [(-3,7,2,1,True,False),(-4,8,-2,2,False,True),(1,9,4,-3,True,True),(-5,1,-3,-2,False,False),(0,6,3,0,False,True)]:
 lsign=r'\le' if leftclosed else '<';rsign=r'\le' if rightclosed else '<'
 endpoints=[s.Rational(lo-B,A),s.Rational(hi-B,A)];left,right=sorted(endpoints)
 incl=(leftclosed,rightclosed) if A>0 else (rightclosed,leftclosed)
 interval=('[' if incl[0] else '(')+tex(left)+','+tex(right)+(']' if incl[1] else ')')
 add('solve-a-compound-inequality-including-sign-reversal',fr'Solve `{lo}{lsign}{tex(A*x+B)}{rsign}{hi}` in interval notation.',fr'Subtract `{B}` from all three parts, giving `{lo-B}{lsign}{tex(A*x)}{rsign}{hi-B}`. Divide every part by `{A}`.'+(' Reverse both inequality signs because the divisor is negative.' if A<0 else ' The positive divisor preserves the signs.'),fr'In increasing input order the endpoints are `{tex(left)}` and `{tex(right)}`. Carry each original endpoint\'s strict or inclusive status with it. The solution interval is `{interval}`.',coverage='Positive/negative coefficient, strict/inclusive/mixed endpoints, and shifted middle expressions.')

# Quadratic features, vertex rewrites, actual supplied graphs, and intersections.
def quad_work(A,H,K):
 F=s.expand(A*(x-H)**2+K);roots=s.solve(F,x);realroots=[r for r in roots if r.is_real];yr=F.subs(x,0)
 range_=fr'[{tex(K)},\infty)' if A>0 else fr'(-\infty,{tex(K)}]'
 zero_text='There are no real x-intercepts because solving for the square would require a negative value.' if not realroots else 'The x-intercepts are '+', '.join(math_text('('+tex(r)+',0)') for r in realroots)+'.'
 return F,[fr'The vertex is `({tex(H)},{tex(K)})` and symmetry axis `x={tex(H)}`. The multiplier `{tex(A)}` opens '+('upward' if A>0 else 'downward')+fr', so the range is `{range_}`.',fr'For the y-intercept substitute zero: `y={tex(A)}(0-({tex(H)}))^2+({tex(K)})={tex(yr)}`, giving `(0,{tex(yr)})`. For x-intercepts set y to zero and obtain `(x-({tex(H)}))^2={tex(-s.Rational(K)/A)}`. '+zero_text]
for A,H,K in [(1,2,-4),(-2,-1,8),(2,1,3),(s.Rational(1,2),-2,0),(-1,0,-2)]:
 F,steps=quad_work(A,H,K)
 add('read-vertex-form-and-intercepts',fr'For `y={tex(A*(x-H)**2+K)}`, find the vertex, symmetry axis, intercepts, and range.',*steps,coverage='Up/down opening; two, one, or no real zeros; fractional multiplier and signed shifts.')
for A,B,C in [(1,4,1),(2,-2,3),(-1,6,-5),(3,0,-2),(-2,-4,1)]:
 H=-s.Rational(B,2*A);F=A*x*x+B*x+C;K=F.subs(x,H);eq(F,s.expand(A*(x-H)**2+K));ran=fr'[{tex(K)},\infty)' if A>0 else fr'(-\infty,{tex(K)}]'
 add('rewrite-standard-form-without-a-separate-completing-square-algorithm',fr'Write `y={tex(F)}` in vertex form. Give its vertex and range.',fr'Use the vertex formula: `h=-({B})/(2({A}))={tex(H)}`. Evaluate the original rule there: `k={A}({tex(H)})^2+({B})({tex(H)})+({C})={tex(K)}`.',fr'Thus `y={tex(A*(x-H)**2+K)}`, with vertex `({tex(H)},{tex(K)})`. Expanding this form reproduces `{tex(F)}`. Since a is '+('positive' if A>0 else 'negative')+fr', the vertex is a '+('minimum' if A>0 else 'maximum')+fr' and the range is `{ran}`.',coverage='Integer/fractional vertex, zero linear term, and both opening directions.')
for A,H,K in [(1,-1,-2),(-1,2,3),(2,1,-3),(s.Rational(1,2),-2,1),(-2,0,2)]:
 F=A*(x-H)**2+K;p=(H+2,4*A+K)
 fig=graph(curves=[(s.lambdify(x,F,'math'),'')],markers=[(H,K),p],bounds=(H-3,H+3,min(K,p[1])-2,max(K,p[1])+2),label='Parabola with marked vertex and one additional point')
 add('write-a-quadratic-from-a-supplied-graph',fr'Write the shown parabola\'s equation in vertex form. {fig}',fr'The marked vertex gives `y=a({tex(x-H)})^2+({tex(K)})`. Substitute the other marked point `({tex(p[0])},{tex(p[1])})`: `{tex(p[1])}=4a+({tex(K)})`.',fr'Subtract the vertex height and divide by 4 to obtain `a={tex(A)}`. Therefore `y={tex(F)}`. Substituting each marked point checks the vertex and scale.',coverage='Positive/negative and fractional vertical multipliers; varied vertex locations.')
for F,G in [(x*x,2*x+3),(x*x,2*x-1),(x*x,2*x-3),(-x*x+4,x+2),(2*x*x,x+1)]:
 diff=s.expand(F-G);roots=s.solve(diff,x);valid=[r for r in roots if r.is_real]
 pts=[(r,s.simplify(F.subs(x,r))) for r in valid]
 for u,v in pts:eq(G.subs(x,u),v)
 answer='There are no real intersections.' if not pts else 'The intersections are '+', '.join(math_text('('+tex(u)+','+tex(v)+')') for u,v in pts)+'.'
 add('solve-a-line-parabola-system',fr'Find every intersection of `y={tex(F)}` and `y={tex(G)}`.',fr'At an intersection the two heights agree: `{tex(F)}={tex(G)}`. Rearrange to `{tex(diff)}=0`. '+quadratic_work(diff)+' The real x-values are '+(', '.join(math_text(tex(r)) for r in valid)+' as the real x-values.' if valid else 'a negative discriminant, so there are no real x-values.'),fr'For each retained input substitute into an original rule to find its matching height. '+answer+' Check both original equations for every reported pair.',coverage=fr'{len(valid)} real intersection(s); includes tangency and disjoint graphs.')

# Polynomial recognition, multiplicity, and graph reconstruction.
for k in range(5):
 F=(k+2)*x**(k%3+2)-3*x+1;G=2+x-(k+1)*x**3;N=x**s.Rational(1,k+2);J=(k+1)/x
 if k==4:F=s.Integer(7)
 parts=[tex(F),tex(G),tex(N),tex(J)]
 add('recognize-polynomials-and-leading-terms','Classify these expressions as polynomials or not. For each polynomial, give its degree and leading coefficient: '+', '.join(math_text(v) for v in parts)+'.',fr'The first two use only nonnegative integer powers of x. The first has degree `{s.degree(F,x)}` and leading coefficient `{tex(s.LC(s.Poly(F,x)))}`; the second, when ordered by descending power, has degree 3 and leading coefficient `{-k-1}`.',fr'The third uses a fractional variable exponent; the fourth has x in a denominator, equivalent to exponent -1. Neither is a polynomial. A nonzero constant such as 7 is a polynomial of degree zero.',coverage='Mixed nonnegative, fractional and negative exponents, out-of-order polynomials, and a nonzero constant.')
for r,u,odd,even,A in [(-1,2,3,2,1),(-1,3,3,2,-2),(2,-3,5,2,1),(1,-2,3,4,-1),(-3,2,3,2,2)]:
 degree=odd+even
 add('recognize-a-flattened-crossing',fr'For `y={A}({tex(x-r)})^{odd}({tex(x-u)})^{even}`, give degree, leading term, zeros with multiplicities, and local crossing/touching behavior.',fr'The degree is `{odd}+{even}={degree}` and multiplying leading terms gives `{tex(A*x**degree)}`. The root `{r}` has multiplicity {odd}; the root `{u}` has multiplicity {even}.',fr'At `{r}`, the odd repeated factor changes sign, so the graph crosses and flattens. At `{u}`, the even factor does not change sign, so the graph touches without crossing. The scale `{A}` changes heights but not root multiplicities.',coverage='Both orderings of the roots, signed scale, odd multiplicity 3 or 5, even multiplicity 2 or 4.')
for r,u,A in [(-1,2,1),(-2,1,-1),(1,3,2),(-3,-1,s.Rational(1,2)),(-2,2,-2)]:
 F=A*(x-r)**2*(x-u);v=F.subs(x,0)
 fig=graph(curves=[(s.lambdify(x,F,'math'),'')],markers=[(r,0),(u,0),(0,v)],bounds=(min(r,u)-1,max(r,u)+1,min(-4,float(v)-2),max(4,float(v)+2)),label='Degree-three polynomial with a touching zero, crossing zero and a marked nonzero point')
 add('construct-a-polynomial-from-an-actual-graph',fr'The shown graph is a degree-three polynomial. Find its factored equation and end behavior. Its marked zeros have the displayed touching/crossing behavior. {fig}',fr'The touch at `{r}` requires multiplicity 2 and the crossing at `{u}` multiplicity 1. These already total degree 3, so write `y=c({tex(x-r)})^2({tex(x-u)})`.',fr'Use `(0,{tex(v)})`: `{tex(v)}=c({-r})^2({-u})`, giving `c={tex(A)}`. Thus `y={tex(F)}`. The leading term is `{tex(A*x**3)}`, so the left end is '+('down and the right end up.' if A>0 else 'up and the right end down.'),coverage='Different signed root locations and positive/negative integer/fractional scales.')
for roots,A in [(((-2,1),(1,2),(3,1)),1),(((-3,2),(-1,1),(2,1)),-1),(((-2,1),(2,2)),s.Rational(1,2)),(((1,2),(3,1)), -2),(((-3,1),(-1,2),(2,1)),s.Rational(-1,2))]:
 base=s.prod((x-r)**m for r,m in roots);F=A*base;v=F.subs(x,0);degree=sum(m for _,m in roots)
 desc=', '.join(fr'{"crossing" if m%2 else "touching"} at `{r}`' for r,m in roots)
 add('construct-with-a-different-degree-and-scale',fr'Find the least-degree polynomial {desc}, and passing through `(0,{tex(v)})`.',fr'Use multiplicity 1 for every crossing and 2 for every touch. Their total gives least degree `{degree}`. Thus the unknown-scale form is `y=c({tex(base)})`.',fr'At input zero this gives `{tex(v)}=c({tex(base.subs(x,0))})`, so `c={tex(A)}`. The required equation is `y={tex(F)}`. The factor multiplicities give the requested crossings/touches, and substitution checks the point.',coverage='Degree-three and degree-four least-degree models, signs, and fractional scales.')

# Rational expressions, holes, asymptotes, and equations with original restrictions.
for r,c,d,e,scale in [(1,-1,2,4,1),(-2,1,-1,3,2),(3,-2,1,-3,-1),(-1,2,-3,1,1),(2,-3,3,-1,s.Rational(1,2))]:
 An=s.expand(scale*(x-r)*(x-c));Bn=x-d;Cn=x-c;Dn=x-e
 result=s.factor((An/Bn)/(Cn/Dn));excl=sorted(set([d,e,c]))
 eq(result,scale*(x-r)*(x-e)/(x-d))
 add('divide-and-exclude-zeros-of-the-divisor',fr'Simplify `\frac{{{tex(An)}}}{{{tex(Bn)}}}\div\frac{{{tex(Cn)}}}{{{tex(Dn)}}}`. State every original excluded input.',fr'The original denominators exclude `{d}` and `{e}`; the divisor itself is zero at `{c}`, which is also excluded. Factor the first numerator as `{tex(scale)}({tex(x-r)})({tex(x-c)})`.',fr'Multiply by the reciprocal of the divisor, then cancel the common factor `{tex(x-c)}`. The result is `{tex(result)}`, with `x\notin\{{'+','.join(map(str,excl))+r'\}`. Every exclusion survives cancellation.',coverage='All three original exclusions, signed zeros, and positive/negative or fractional scale.')
for N1,D1,N2,D2,sign in [(3,x+2,1,x-1,-1),(1,x-2,-3,(x-2)*(x+1),1),(1,x+1,2,(x+1)**2,-1),(2,x-1,3,x+2,1),(1,(x-2)*(x+3),1,x+3,-1)]:
 lcd=s.lcm(D1,D2);top=s.expand(N1*s.cancel(lcd/D1)+sign*N2*s.cancel(lcd/D2));result=s.factor(top/lcd);excl=sorted(set(s.solve(D1*D2,x)))
 eq(result,N1/D1+sign*N2/D2)
 add('add-and-subtract-with-unlike-denominators',fr'Simplify `\frac{{{tex(N1)}}}{{{tex(s.expand(D1))}}}'+('+' if sign>0 else '-')+fr'\frac{{{tex(N2)}}}{{{tex(s.expand(D2))}}}` and give original restrictions.',fr'Factor the denominators and exclude `'+','.join(tex(v) for v in excl)+fr'`. A least common denominator is `{tex(s.factor(lcd))}`. Rewrite each numerator using the missing factor, keeping the '+('addition' if sign>0 else 'subtraction')+' sign on its entire contribution.',fr'The common-denominator numerator is `({tex(N1)})({tex(s.cancel(lcd/D1))})+({sign})({tex(N2)})({tex(s.cancel(lcd/D2))})={tex(top)}`. Factoring and canceling any common whole factors gives `{tex(result)}`. Retain the original excluded inputs even if a factor disappears.',coverage='Sum/difference, separate factors, one denominator dividing another, repeated factors and final cancellation.')
for c,r,p,A in [(2,-3,1,2),(-2,1,3,2),(3,-1,-2,-1),(1,2,-1,s.Rational(1,2)),(-3,-3,1,-2)]:
 reduced=A*(x-r)/(x-p);hole=s.simplify(reduced.subs(x,c));yi=s.simplify(reduced.subs(x,0));assert p not in {c,r}
 intercept_text=fr'The allowed numerator zero is `{r}`, giving `({r},0)`.' if r!=c else fr'The only reduced numerator zero is `{r}`, which is an original excluded input. Thus there is no x-intercept; the hole has height zero.'
 add('separate-a-hole-an-asymptote-and-a-zero',fr'For `y=\frac{{{tex(A)}({tex(x-c)})({tex(x-r)})}}{{({tex(x-c)})({tex(x-p)})}}`, give original domain, hole, vertical asymptote and both intercepts.',fr'The original denominator excludes `{c}` and `{p}`. Cancel only `{tex(x-c)}` to get `y={tex(reduced)}` on the original domain.',fr'At the canceled input `{c}`, the reduced height is `{tex(hole)}`, giving hole `({c},{tex(hole)})`. The remaining denominator gives asymptote `x={p}`. {intercept_text} Substituting zero gives the y-intercept `(0,{tex(yi)})`. Domain is all reals except the two original exclusions.',coverage='Different orderings and signed/fractional scales; also a canceled zero that is a hole, not an intercept.')
for u,v,k in [(-1,2,1),(-2,1,2),(1,3,-1),(-3,2,3),(-2,3,-2)]:
 # A/(x-u)+B/(x-v)=C/((x-u)(x-v)): clearing leaves k(x-u)(x-v)=0.
 # Use linear numerators, so both original poles become algebraic candidates.
 A=k*(x-u);B=k*(x-v);C=s.expand(A*(x-v)+B*(x-u)-k*(x-u)*(x-v));eq(A*(x-v)+B*(x-u)-C,k*(x-u)*(x-v))
 add('clear-denominators-solve-and-reject-an-excluded-result',fr'Solve `\frac{{{tex(A)}}}{{{tex(x-u)}}}+\frac{{{tex(B)}}}{{{tex(x-v)}}}=\frac{{{tex(C)}}}{{({tex(x-u)})({tex(x-v)})}}`. Give original restrictions and the valid real solution set.',fr'The original denominators exclude `{u}` and `{v}`. On that restricted domain multiply by `({tex(x-u)})({tex(x-v)})`, giving `({tex(A)})({tex(x-v)})+({tex(B)})({tex(x-u)})={tex(C)}`.',fr'Move all terms to one side and factor: `{tex(k*(x-u)*(x-v))}=0`. The only algebraic candidates are `{u}` and `{v}`, both excluded originally. Hence the original equation has solution set `\varnothing`.',coverage='Different signed original poles and nonunit coefficients; every algebraic candidate is excluded.')
for c,p,A,B in [(0,-2,3,1),(1,3,-2,4),(-2,1,1,2),(2,-1,4,-3),(-1,2,-3,2)]:
 F=(x-c)*(A*x+B);D=(x-c)*(2*x-2*p);eq(s.limit(F/D,x,s.oo),s.Rational(A,2))
 add('equal-degrees-use-the-ratio-of-leading-coefficients',fr'For `y=\frac{{{tex(s.expand(F))}}}{{{tex(s.expand(D))}}}`, give the horizontal asymptote and original excluded inputs.',fr'Both polynomials have degree 2 and leading coefficients `{A}` and 2. Dividing by `x^2` makes lower-power terms vanish at either end, leaving ratio `{tex(s.Rational(A,2))}`.',fr'Thus the horizontal asymptote is `y={tex(s.Rational(A,2))}`. Factor the original denominator as `({tex(x-c)})({tex(2*x-2*p)})`; its zeros `{c}` and `{p}` remain excluded even though the factor `{tex(x-c)}` cancels.',coverage='Both asymptote signs and fractional/integer heights, canceled factors, and a zero excluded input.')
for H,Q,Rr in [(1,x+2,3),(-2,2*x-1,-2),(2,-x+1,1),(-1,x-3,-3),(3,2*x+1,2)]:
 D=x-H;F=s.expand(D*Q+Rr);q,r,steps=division(F,D);roots=[z for z in s.solve(F,x) if z.is_real];yi=s.simplify(F.subs(x,0)/D.subs(x,0))
 add('find-a-slant-asymptote-by-division',fr'For `y=\frac{{{tex(F)}}}{{{tex(D)}}}`, give quotient, remainder, slant and vertical asymptotes, and both kinds of intercept.',*steps,fr'Thus `y={tex(Q)}+\frac{{{Rr}}}{{{tex(D)}}}` for `x\ne{H}`. The fractional term tends to zero at both ends, giving slant asymptote `y={tex(Q)}`. Its nonzero numerator leaves vertical asymptote `x={H}`; there is no horizontal asymptote.',fr'At input zero the height is `{tex(yi)}`. For the x-intercepts, '+quadratic_work(F)+' Therefore '+('the real x-intercepts are '+', '.join(math_text('('+tex(z)+',0)') for z in roots)+'.' if roots else 'the discriminant is negative, so there are no real x-intercepts.'),coverage='Positive/negative slant slopes and signed remainders; exact rational, irrational, or absent zeros.')
for valid,p,k in [(-1,2,1),(1,-2,2),(3,-1,-1),(-2,3,3),(2,-3,-2)]:
 # Clearing x(x-p) leaves k*x*(x-valid)=0; 0 is excluded and valid is retained.
 A=k*x+k*(p-valid);B=k*x;C=s.expand(A*x+B*(x-p)-k*x*(x-valid));eq(A*x+B*(x-p)-C,k*x*(x-valid))
 lhs=A/(x-p)+B/x;rhs=C/(x*(x-p));eq(lhs.subs(x,valid),rhs.subs(x,valid))
 add('reject-a-zero-candidate-excluded-by-the-original-equation',fr'Solve `\frac{{{tex(A)}}}{{{tex(x-p)}}}+\frac{{{tex(B)}}}{{x}}=\frac{{{tex(C)}}}{{x({tex(x-p)})}}`. Give original restrictions and the solution set.',fr'The original denominators exclude 0 and `{p}`. Multiply by `x({tex(x-p)})` only on that domain. The cleared equation is `({tex(A)})x+({tex(B)})({tex(x-p)})={tex(C)}`.',fr'Rearranging and factoring gives `{tex(k*x*(x-valid))}=0`, so the algebraic candidates are 0 and `{valid}`. Reject zero, but `{valid}` is allowed. In the original equation both sides at `{valid}` equal `{tex(s.simplify(lhs.subs(x,valid)))}`. The solution set is `\{{{valid}\}}`.',coverage='Zero as an excluded candidate, signed valid roots and poles, positive/negative multipliers.')
for c,r,k in [(1,-2,1),(-2,3,2),(3,-1,-1),(0,2,3),(-1,-3,-2)]:
 F=s.expand(k*(x-c)*(x-r));G=k*(x-r)
 add('recognize-an-identity-on-a-restricted-domain',fr'Solve `\frac{{{tex(F)}}}{{{tex(x-c)}}}={tex(G)}` over the reals.',fr'The original denominator excludes `{c}`. Factor the numerator as `{k}({tex(x-c)})({tex(x-r)})`. Cancel the common nonzero factor for every allowed input.',fr'The reduced equation is `{tex(G)}={tex(G)}`, true for all allowed inputs. Thus the solution set is `\mathbb R\setminus\{{{c}\}}`; an identity after cancellation does not restore the original excluded input.',coverage='Signed and zero excluded inputs, nonunit coefficients, and full-domain solution sets with a hole.')

# Circle/diamond equations and line-circle intersections.
for H,K,Rr in [(1,-2,2),(-3,1,1),(0,2,3),(-2,-1,2),(2,0,1)]:
 add('scale-and-translate-a-circle',fr'Write the equation of the circle centered at `({H},{K})` with radius `{Rr}`. Give domain and range.',fr'Use `(x-h)^2+(y-k)^2=r^2` with `h={H},k={K},r={Rr}`. This gives `({tex(x-H)})^2+(y-({K}))^2={Rr*Rr}`.',fr'The left/right extremes are `{H-Rr}` and `{H+Rr}`, so domain is `[{H-Rr},{H+Rr}]`. Bottom/top heights are `{K-Rr}` and `{K+Rr}`, so range is `[{K-Rr},{K+Rr}]`. All boundary points are included.',coverage='Both signs and zero coordinates; radius 1 and larger; radius squared on the right.')
for H,K,A,B in [(1,0,2,3),(-2,1,1,2),(0,-2,3,1),(2,2,2,1),(-1,0,1,3)]:
 pts=[(H-A,K),(H,K-B),(H+A,K),(H,K+B)];fig=point_graph(pts+[pts[0]],label='Closed diamond with its four vertices marked')
 add('write-an-equation-from-a-supplied-diamond-graph',fr'Write an absolute-value equation for the diamond shown. {fig}',fr'The midpoint of opposite vertices is `({H},{K})`. The horizontal half-width is `{A}` and the vertical half-height is `{B}`.',fr'Insert these into `|x-h|/a+|y-k|/b=1`: `\frac{{|{tex(x-H)}|}}{{{A}}}+\frac{{|y-({K})|}}{{{B}}}=1`. Each marked vertex makes one absolute-value term 1 and the other zero.',coverage='Both center signs, zero centers, and horizontal versus vertical elongation.')
for R2,m,b in [(10,1,2),(5,-1,1),(25,0,3),(10,1,0),(5,2,0)]:
 F=s.expand(x*x+(m*x+b)**2-R2);roots=s.solve(F,x);pts=[(z,s.simplify(m*z+b)) for z in roots];assert len(roots)==2 and all(z.is_real for z in roots)
 for u,v in pts:eq(u*u+v*v,R2)
 add('solve-a-line-circle-system-with-two-intersections',fr'Find all intersections of `x^2+y^2={R2}` and `y={tex(m*x+b)}`.',fr'Substitute the line into the circle: `x^2+({tex(m*x+b)})^2={R2}`. Expand and move all terms to get `{tex(F)}=0`.',quadratic_work(F)+fr' Thus `x={tex(roots[0])}` or `x={tex(roots[1])}`. Substitute in the line to pair each input with a height: '+', '.join(math_text('('+tex(u)+','+tex(v)+')') for u,v in pts)+'. Each pair also satisfies the circle.',coverage='Positive/negative/horizontal slopes, centered and shifted lines, integer and radical coordinates.')
for Rr,orientation,tangent in [(1,'horizontal',True),(2,'vertical',False),(3,'vertical',True),(1,'horizontal',False),(2,'horizontal',True)]:
 coord=Rr if tangent else Rr+1;line=('y' if orientation=='horizontal' else 'x')+fr'={coord}';left=Rr*Rr-coord*coord
 point=fr'(0,{coord})' if orientation=='horizontal' else fr'({coord},0)'
 add('recognize-tangency-and-no-intersection',fr'Find every real intersection of `x^2+y^2={Rr*Rr}` with `{line}`.',fr'Substitute the fixed coordinate `{coord}` into the circle. The other coordinate squared must equal `{Rr*Rr}-{coord*coord}={left}`.',('A square is zero only at zero, giving exactly one point `'+point+'`. The line is tangent there.' if tangent else r'A real square cannot be negative. Therefore the solution set is `\varnothing`; this line lies outside the circle.'),coverage='Tangent and disjoint cases, horizontal and vertical lines, several radii.')

# Absolute-value graphs/equations/inequalities and square-root graphs/equations.
for A,H,K in [(-1,2,3),(-2,-1,3),(-3,0,0),(-1,-2,-1),(-2,1,1)]:
 F=A*s.Abs(x-H)+K;roots=s.solve(F,x);yr=F.subs(x,0)
 fig=graph(paths=[[(H-4,4*A+K),(H,K),(H+4,4*A+K)]],markers=[(H,K),(0,yr)],bounds=(H-4,H+4,4*A+K-1,K+1),label='Worked sketch of the downward-opening V')
 zero='There are no x-intercepts because the maximum height is negative.' if not roots else 'Set y to zero and solve `|x-('+str(H)+')|='+tex(-s.Rational(K,A))+'`, giving '+', '.join(math_text('('+tex(v)+',0)') for v in roots)+'.'
 add('reflect-and-stretch',fr'Sketch `y={tex(F)}` and give vertex, intercepts, domain and range.',fr'The vertex is `({H},{K})`. The negative multiplier reflects the V downward and its magnitude `{abs(A)}` scales the heights. At input zero, `y={tex(yr)}`, so the y-intercept is `(0,{tex(yr)})`. '+zero,fr'The domain is `\mathbb R` and range `(-\infty,{K}]`, because the vertex is the highest point. Draw two straight arms decreasing away from the vertex. {fig}',coverage='Two, one, or no x-intercepts; signed translations and different negative multipliers.')
for A,H,K in [(1,-1,2),(2,2,-1),(-1,-2,2),(-2,1,3),(3,0,0)]:
 F=A*s.Abs(x-H)+K;p=(H+2,2*A+K);left=(H-3,3*A+K);right=(H+3,3*A+K)
 fig=graph(paths=[[left,(H,K),right]],markers=[(H,K),p],bounds=(H-4,H+4,min(K,p[1])-2,max(K,p[1])+2),label='V graph with marked vertex and another point')
 zeros=s.solve(F,x)
 zero_answer=('There are no real zeros because the required absolute value is negative.' if not zeros else 'The distinct zeros are '+', '.join(math_text(tex(z)) for z in zeros)+'. '+('Both signs give the same vertex input when the bound is zero.' if len(zeros)==1 else 'The two signs give two different inputs, each checked by substitution.'))
 add('write-an-absolute-value-equation-from-a-supplied-graph',fr'Write an absolute-value equation for the graph, and give all zeros. {fig}',fr'The vertex gives `y=a|{tex(x-H)}|+({K})`. Substitute point `({p[0]},{p[1]})`: `{p[1]}=2a+({K})`, hence `a={A}`.',fr'The equation is `y={tex(F)}`. For zeros solve `|{tex(x-H)}|={tex(-s.Rational(K,A))}`; {zero_answer}',coverage='Upward/downward V graphs, signed vertices, integer/fractional zeros and zero/one/two-zero cases.')
for key,outside in [('read-a-bounded-inequality-from-a-v',False),('read-an-outside-inequality-from-a-v',True)]:
 for A,B,Rr,closed,scale in [(1,2,3,False,1),(2,-1,4,True,1),(-3,2,5,False,2),(2,3,1,True,2),(-1,-2,2,True,1)]:
  comparator=(r'\ge' if closed else '>') if outside else (r'\le' if closed else '<')
  lo,hi=sorted([s.Rational(-Rr-B,A),s.Rational(Rr-B,A)])
  if outside:interval=r'(-\infty,'+tex(lo)+(']' if closed else ')')+r'\cup'+('[' if closed else '(')+tex(hi)+r',\infty)'
  else:interval=('[' if closed else '(')+tex(lo)+','+tex(hi)+(']' if closed else ')')
  add(key,fr'Solve `{scale}|{tex(A*x+B)}|{comparator}{scale*Rr}` in interval notation.',fr'Divide by positive `{scale}` to isolate the absolute value with bound `{Rr}`. '+(fr'An outside condition splits into `{tex(A*x+B)}'+(' <= ' if closed else ' < ')+fr'{-Rr}` or `{tex(A*x+B)}'+(' >= ' if closed else ' > ')+fr'{Rr}`.' if outside else fr'A bounded condition puts the inner expression between `{-Rr}` and `{Rr}`.'),fr'Solve the resulting linear '+('inequalities' if outside else 'compound inequality')+fr'; the boundary inputs are `{tex(lo)}` and `{tex(hi)}`.'+(' Reverse signs when dividing by the negative inner coefficient.' if A<0 else '')+fr' The solution is `{interval}`. '+('Equality allows the boundary points.' if closed else 'The strict sign excludes boundary points.'),coverage='Strict/inclusive boundaries, positive/negative inner coefficient, and one isolation step.')
for A,H,K in [(1,2,3),(2,-1,1),(3,0,-2),(s.Rational(1,2),-2,2),(2,1,-1)]:
 F=-A*s.sqrt(x-H)+K;p=(H+1,K-A)
 fig=graph(curves=[(s.lambdify(x,F,'math'),'')],markers=[(H,K),p],bounds=(H-1,H+9,K-4*A-1,K+1),label='Worked square-root sketch with endpoint and another point')
 add('reflect-and-stretch-a-square-root-graph',fr'Sketch `y={tex(F)}`; give endpoint, another point, domain and range.',fr'The radicand requires `x-{H}\ge0`, hence domain `[{H},\infty)`. It vanishes at the endpoint `({H},{K})`. At input `{H+1}`, the radicand is 1 and the height is `{tex(K-A)}`.',fr'The negative outside multiplier reflects the root graph downward. It starts at height `{K}` and decreases without bound, so range is `(-\infty,{K}]`. Plot the endpoint and the extra point, then continue the smooth root branch to the right. {fig}',coverage='Positive/negative shifts, several negative multipliers including a fraction, exact anchor points.')
for A,H,K in [(1,2,-1),(-2,-1,3),(3,0,2),(-1,3,0),(s.Rational(1,2),-2,-3)]:
 F=A/(x-H)+K;pts=[(H-1,K-A),(H+1,K+A)]
 add('track-reciprocal-asymptotes-and-branches',fr'For `y={tex(F)}`, give both asymptotes, domain, range and one point on each branch.',fr'The denominator vanishes at `{H}`, giving vertical asymptote `x={H}` and excluded input `{H}`. The nonzero reciprocal term approaches zero at either end but never equals zero, so the horizontal asymptote is `y={K}` and that height is absent from the range.',fr'Thus domain is `\mathbb R\setminus\{{{H}\}}` and range `\mathbb R\setminus\{{{K}\}}`. At inputs `{H-1}` and `{H+1}` the denominator is -1 and 1, giving points `({H-1},{tex(K-A)})` and `({H+1},{tex(K+A)})`, one on each side of the pole.',coverage='Both reciprocal signs, zero and nonzero shifts, integer/fractional multipliers.')
for U,V,H in [(2,-1,1),(3,-1,1),(1,-2,-1),(4,-2,2),(2,-3,-2)]:
 t=x-H;A=U+V;B=-U*V;rad=s.expand(A*t+B)
 for root in [H+U,H+V]:eq(rad.subs(x,root),(root-H)**2)
 add('solve-one-radical-and-reject-an-extraneous-candidate',fr'Solve `\sqrt{{{tex(rad)}}}={tex(t)}` over the reals.',fr'The radicand must be nonnegative and the right side `{tex(t)}` must be nonnegative. Squaring gives `{tex(rad)}=({tex(t)})^2`, which rearranges and factors as `({tex(t-U)})({tex(t-V)})=0`.',fr'The candidates are `{H+U}` and `{H+V}`. At `{H+U}`, the two original sides both equal `{U}`. At `{H+V}`, the principal square root is `{abs(V)}`, while the right side is `{V}<0`, so it fails. The valid real solution set is `\{{{H+U}\}}`.',coverage='Shifted right side, positive/negative radicand coefficient, and explicit original-equation rejection.')
for U,V,L,H in [(-1,2,2,-1),(-2,1,3,2),(0,1,0,1),(-1,2,3,2),(-2,-1,4,-2)]:
 t=x-H;A=2*L+U+V;B=L*L-U*V;rad=s.expand(A*t+B);rhs=t+L
 for z in [H+U,H+V]:eq(rad.subs(x,z),rhs.subs(x,z)**2);assert rhs.subs(x,z)>=0
 add('solve-one-radical-with-two-valid-candidates',fr'Solve `\sqrt{{{tex(rad)}}}={tex(rhs)}` over the reals.',fr'Require both a nonnegative radicand and a nonnegative right side before squaring. Squaring and rearranging gives `({tex(t-U)})({tex(t-V)})=0`, so candidates are `{H+U}` and `{H+V}`.',fr'Check the original equation at `{H+U}`: the radicand is `{tex(rad.subs(x,H+U))}` and both sides equal `{U+L}`. At `{H+V}`, the radicand is `{tex(rad.subs(x,H+V))}` and both sides equal `{V+L}`. Both candidates are valid, so the solution set is `\{{{H+U},{H+V}\}}`.',coverage='Both valid roots, signed shifts and candidates including zero, with full substitution checks.')

# Function notation, actual graphs with endpoint inclusion, formula domains and restricted functions.
for A,B,C in [(1,2,-3),(2,-1,1),(-1,3,2),(3,0,-2),(1,-4,0)]:
 F=A*x*x+B*x+C;fah=s.expand(F.subs(x,a+h));f2a=s.expand(F.subs(x,2*a));eq(fah,A*(a+h)**2+B*(a+h)+C)
 add('substitute-expressions-as-inputs',fr'For `f(x)={tex(F)}`, simplify `f(a+h)` and `f(2a)`.',fr'Replace every input x by the whole expression `a+h`: `f(a+h)={A}(a+h)^2+({B})(a+h)+({C})`. Use `(a+h)^2=a^2+2ah+h^2`, then distribute to obtain `{tex(fah)}`.',fr'For the other input, `f(2a)={A}(2a)^2+({B})(2a)+({C})={tex(f2a)}`. Parentheses keep the full substituted input inside every operation.',coverage='Both quadratic/linear coefficient signs, missing linear/constant terms and symbolic inputs.')
for H,K,firstopen,lastopen in [(0,1,True,False),(1,1,False,True),(-1,2,True,True),(2,-1,False,False),(-2,-2,True,False)]:
 pts=[(-2+H,1+K),(H,3+K),(3+H,K)];opens=([0] if firstopen else [])+([2] if lastopen else []);fig=point_graph(pts,label='Piecewise-linear graph with open/closed endpoints',open_indices=opens)
 dom=('(' if firstopen else '[')+fr'{H-2},{H+3}'+(')' if lastopen else ']');ran=('(' if lastopen else '[')+fr'{K},{K+3}]'
 inputs=[H+2] if firstopen else [H-2,H+2]
 add('read-open-and-closed-endpoints-from-an-actual-graph',fr'The shown graph consists only of the displayed segments. Find `f({H})`, all inputs with output `{K+1}`, domain and range. {fig}',fr'The closed vertex has input `{H}` and height `{K+3}`, so `f({H})={K+3}`. On the descending segment the target height is attained at input `{H+2}`. The other matching endpoint is '+('open and excluded.' if firstopen else fr'closed, so input `{H-2}` also works.'),fr'The complete level set is `\{{'+','.join(map(str,inputs))+fr'\}}`. The horizontal extent with its endpoint marks gives domain `{dom}`. The minimum height occurs at the right endpoint, '+('excluded' if lastopen else 'included')+fr', and the highest height is included, giving range `{ran}`.',coverage='Open/closed left and right endpoints, repeated level values, attained and unattained range bounds.')
for H,K,L in [(2,3,-1),(-1,2,-3),(0,-2,0),(3,0,2),(-2,-1,-4)]:
 # Separate denominator, radical with upper bound, and combined lower bound plus an exclusion.
 radroot=-L;excl=H
 combined=(fr'[{radroot},\infty)' if excl<radroot else fr'({radroot},\infty)' if excl==radroot else fr'[{radroot},{excl})\cup({excl},\infty)')
 add('determine-restrictions-from-formulas',fr'Give the real domains of `f(x)=1/({tex(x-H)})`, `g(x)=\sqrt{{{tex(K-x)}}}`, and `q(x)=\sqrt{{{tex(x+L)}}}/({tex(x-H)})`.',fr'The first denominator requires `x\ne{H}`, so its domain is `\mathbb R\setminus\{{{H}\}}`. The second radicand requires `{K}-x\ge0`, hence domain `(-\infty,{K}]`.',fr'For q, require `x+({L})\ge0`, giving `x\ge{radroot}`, and independently exclude `{H}`. Their intersection is `{combined}`. If the denominator exclusion is already outside the radical domain, it removes no additional allowed input.',coverage='An interior exclusion, endpoint exclusion, or redundant exclusion combined with a radical bound.')
for low,high,target in [(-3,1,9),(-1,3,9),(-2,0,4),(0,2,4),(-3,-1,1)]:
 assert low<=high
 mi=0 if low<=0<=high else min(low*low,high*high);ma=max(low*low,high*high);roots=[-s.sqrt(target),s.sqrt(target)];valid=[r for r in roots if low<=r<=high];assert len(valid)==1
 add('distinguish-a-restricted-function-from-its-unrestricted-formula',fr'Let `f(x)=x^2` with domain `[{low},{high}]`. Give its range and solve `f(x)={target}` for allowed inputs.',fr'Compare squared endpoint heights `{low*low}` and `{high*high}`'+(' and the vertex height 0, since zero belongs to the interval.' if low<=0<=high else '; the vertex is outside this restricted domain.')+fr' The attained output interval is `[{mi},{ma}]`.',fr'The unrestricted equation `x^2={target}` has candidates `x=\pm{tex(s.sqrt(target))}`. Retain only candidates inside `[{low},{high}]`: `x={tex(valid[0])}`. The domain restriction is part of the function, even when the same formula could be evaluated elsewhere.',coverage='Left/right/both-side restricted domains, changed range, and rejection of one unrestricted root.')

# Operations and compositions.
for Rr,U,A in [(1,2,1),(-1,3,2),(2,-1,-1),(-2,1,1),(3,-2,2)]:
 F=x-Rr;G=A*(x-Rr)*(x-U);sum_=s.expand(F+G);diff=s.expand(G-F);prod=s.expand(F*G);quo=s.cancel(G/F)
 add('add-subtract-multiply-and-divide-outputs',fr'For `f(x)={tex(F)}` and `g(x)={tex(s.expand(G))}`, find `f+g`, `g-f`, `fg`, and `g/f`, with domains.',fr'Add outputs at the same input: `(f+g)(x)=({tex(F)})+({tex(s.expand(G))})={tex(sum_)}`. Subtract the entire f output: `(g-f)(x)=({tex(s.expand(G))})-({tex(F)})={tex(diff)}`. For the product, distribute each term of `({tex(F)})({tex(s.expand(G))})`; the partial products are `({tex(s.expand(x*G))})+({tex(s.expand(-Rr*G))})`, giving `{tex(prod)}`. These polynomial operations have domain `\mathbb R`.',fr'For the quotient, first exclude the zero `{Rr}` of f. Factor g as `{A}({tex(x-Rr)})({tex(x-U)})` and cancel the common factor with f to get `(g/f)(x)={tex(quo)}`, with `x\ne{Rr}` still required.',coverage='Signed shared roots and scales, all four operations, and a canceled divisor zero.')
for A,B,C,Mm,N,U in [(1,-1,0,2,1,2),(2,1,-1,1,-2,-1),(-1,2,3,3,-1,0),(1,0,2,-2,1,1),(3,-2,1,1,2,-2)]:
 F=A*x*x+B*x+C;G=Mm*x+N;com=s.expand(F.subs(x,G));val=com.subs(x,U);eq(val,F.subs(x,G.subs(x,U)))
 add('form-and-evaluate-a-composition',fr'Let `f(t)={tex(F).replace("x","t")}` and `g(x)={tex(G)}`. Find `f(g(x))` and `f(g({U}))`.',fr'Insert the full inner rule into every input position of f: `f(g(x))={A}({tex(G)})^2+({B})({tex(G)})+({C})`. Expanding and combining gives `{tex(com)}`.',fr'At input `{U}`, first `g({U})={tex(G.subs(x,U))}`; then f gives `{tex(val)}`. Substituting `{U}` into the expanded composition gives the same value. Both rules and the composition accept every real input.',coverage='Signed outer/inner coefficients, nonmonic quadratics, negative and zero evaluation inputs.')
for j,(M,N,K) in enumerate([(2,1,3),(3,-2,1),(-2,3,-1),(3,-3,2),(2,-1,-2)]):
 target=(M*x+N)**2+K;correct=j%4;options=[('f(u)=u^2+('+str(K)+')',fr'g(x)={tex(M*x+N)}'),(fr'f(u)={M}u+({N})',fr'g(x)=x^2+({K})'),('f(u)=u^2+('+str(N)+')',fr'g(x)={tex(M*x+K)}'),(fr'f(u)={M}u^2+({K})',fr'g(x)={tex(x+N)}')]
 # Rotate correct option, and check every distractor algebraically.
 forms=[target,M*(x*x+K)+N,(M*x+K)**2+N,M*(x+N)**2+K];assert all(s.expand(z-target)!=0 for z in forms[1:])
 ordering=list(range(4));ordering[0],ordering[correct]=ordering[correct],ordering[0]
 opts=' '.join(fr'{chr(65+k)}: `{options[idx][0]}`, `{options[idx][1]}`.' for k,idx in enumerate(ordering))
 add('recognize-inside-and-outside-in-multiple-choice',fr'Choose the pair with `f(g(x))={tex(target)}`. '+opts,fr'The target first forms `{tex(M*x+N)}`, then squares that full result and adds `{K}`. The inner rule must therefore be `g(x)={tex(M*x+N)}`, and the outer rule `f(u)=u^2+({K})`.',fr'Option `{chr(65+correct)}` has these rules. Composing it gives the target exactly. Reversing the order, moving the constant inside the square, or applying the multiplier to the outside square gives the displayed distractor formulas instead.',coverage='Correct answer appears in different positions; reversed order and misplaced constants are distinct distractors.')
for C,D in [(2,3),(1,1),(3,2),(2,-1),(1,3)]:
 excluded=C*C-D;lo=-D
 add('impose-restrictions-before-simplifying',fr'Let `f(t)=1/(t-{C})` and `g(x)=\sqrt{{{tex(x+D)}}}`. Find `f(g(x))` and its full real domain.',fr'Substitution gives `f(g(x))=1/(\sqrt{{{tex(x+D)}}}-{C})`. The inner square root requires `x\ge{lo}`.',fr'The outer denominator is zero when `\sqrt{{{tex(x+D)}}}={C}`. Squaring this nonnegative equality gives `x={excluded}`. Remove that input from the radical domain: `[{lo},{excluded})\cup({excluded},\infty)`. Both the root restriction and the denominator exclusion must hold.',coverage='Signed radicand shifts and several poles strictly inside the radical domain.')

# General transformations, with actual asymmetric graphs and four-option comparisons.
basepts=[(-2,1),(0,3),(3,0)]
def paired_graph(old,new):
 pts=old+new;xs=[float(z[0]) for z in pts];ys=[float(z[1]) for z in pts]
 return graph(paths=[old,new],bounds=(min(xs)-1,max(xs)+1,min(ys)-1,max(ys)+1),label='Blue original f and orange transformed g')
def options(correct,distractors,j):
 opts=[correct,*distractors];shift=j%4;opts=opts[shift:]+opts[:shift];idx=opts.index(correct)
 return ' '.join(chr(65+i)+': '+math_text(v)+'.' for i,v in enumerate(opts)),chr(65+idx)
for j,(H,K) in enumerate([(2,-1),(-1,2),(3,1),(-2,-2),(1,-3)]):
 transformed=[(u+H,v+K) for u,v in basepts];fig=paired_graph(basepts,transformed)
 correct=fr'f({tex(x-H)})+({K})';opt,letter=options(correct,[fr'f({tex(x+H)})+({K})',fr'f({tex(x-H)})-({K})',fr'f({tex(x+H)})-({K})'],j)
 add('recognize-translations-from-two-actual-graphs',fr'Blue f joins `{basepts}`; orange g joins `{transformed}`, with corresponding vertices in the stated order. Choose the formula for g. '+opt+fig,fr'Every input changes by `{H}` and every output by `{K}`. To feed an old input u, solve `x-({H})=u`, so the new input is `u+({H})`.',fr'Thus `g(x)={correct}`, option `{letter}`. This maps all three blue vertices to the orange vertices. The distractors reverse the horizontal shift, vertical shift, or both.',coverage='Right/left and up/down translations, asymmetric actual graphs, all answer positions.')
for j,C in enumerate([2,-1,s.Rational(1,2),-3,3]):
 transformed=[(u,C*v) for u,v in basepts];fig=paired_graph(basepts,transformed);correct=fr'{tex(C)}f(x)';opt,letter=options(correct,[fr'f({tex(C*x)})',fr'f(x)+({tex(C)})',fr'{tex(-C)}f(x)'],j)
 add('recognize-vertical-scaling-reflection-from-graphs',fr'Blue f joins `{basepts}`; orange g joins `{transformed}`. Choose the rule for g. '+opt+fig,fr'The input coordinates stay fixed. The old nonzero heights 1 and 3 become `{tex(C)}` and `{tex(3*C)}`, so each output is multiplied by `{tex(C)}`.',fr'Therefore `g(x)={correct}`, option `{letter}`. '+('The negative multiplier reflects the graph across the x-axis; ' if C<0 else '')+'Its magnitude '+('stretches' if abs(C)>1 else 'preserves' if abs(C)==1 else 'compresses')+' vertical distances. An inside multiplier would instead change input coordinates.',coverage='Vertical stretch/compression, pure reflection and reflected stretch, positive/negative output factors.')
for j,C in enumerate([-3,2,s.Rational(1,2),s.Rational(-1,2),3]):
 transformed=sorted([(s.Rational(u)/C,v) for u,v in basepts]);fig=paired_graph(basepts,transformed);correct=fr'f({tex(C*x)})';opt,letter=options(correct,[fr'{tex(C)}f(x)',fr'f({tex(x/C)})',fr'f(x)+({tex(C)})'],j)
 add('recognize-horizontal-scaling-reflection-from-graphs',fr'Blue f joins `{basepts}`. Orange g joins `{transformed}` in increasing input order; corresponding points retain their heights. Choose g. '+opt+fig,fr'To reproduce the old input u, the new input must satisfy `({tex(C)})x=u`, so it is `u/({tex(C)})`. The old heights stay unchanged, matching the graph.',fr'Thus `g(x)={correct}`, option `{letter}`. Horizontal distances are multiplied by `{tex(1/abs(C))}`'+(' and reflected across the y-axis' if C<0 else '')+'. Multiplying outputs or using the reciprocal inside gives a different graph.',coverage='Horizontal stretch/compression with and without reflection; nonintegral transformed inputs.')
for factor,pts in [(2,[(-2,1),(0,3),(2,-1)]),(3,[(-1,2),(1,0),(2,4)]),(4,[(0,-1),(1,2),(3,1)]),(s.Rational(3,2),[(-2,0),(2,3),(4,-1)]),(5,[(-1,-2),(0,1),(1,3)])]:
 rows=''.join(fr'<tr><td>{math_text(tex(u))}</td><td>{math_text(tex(v))}</td></tr>' for u,v in pts);table='<table><caption>Complete input/output table for f</caption><thead><tr><th>Input</th><th>Output</th></tr></thead><tbody>'+rows+'</tbody></table>'
 transformed=[(factor*u,v) for u,v in pts]
 add('apply-horizontal-stretching-to-tabular-data',fr'The complete function f is given below. Give every input/output pair of `g(x)=f(x/({tex(factor)}))`. {table}',fr'For each old input u, solve `x/({tex(factor)})=u`, giving new input `x=({tex(factor)})u`. Keep the output paired with that old input.',fr'The transformed pairs are `'+str(transformed)+r'`. Every output remains the same, and input distances are stretched by the stated positive factor. No additional inputs belong to this table-defined function.',coverage='Positive fractional/integer stretch factors and negative, zero, and positive original inputs.')

# Inverses, domain/range swaps and branch selection.
for A,B,lo,hi in [(2,-1,1,4),(-1,2,-2,3),(3,1,0,2),(s.Rational(1,2),-1,-2,4),(-2,-1,-1,2)]:
 F=A*x+B;inv=(x-B)/A;bounds=sorted([F.subs(x,lo),F.subs(x,hi)]);eq(F.subs(x,inv),x);eq(inv.subs(x,F),x)
 add('keep-a-bounded-original-domain',fr'For `f(x)={tex(F)}` on `[{lo},{hi}]`, find the inverse and its domain and range.',fr'Solve `y={tex(F)}` for the old input: `x=(y-({B}))/({tex(A)})`. Rename the new input to obtain `f^{{-1}}(x)={tex(inv)}`.',fr'The endpoint outputs are `{tex(F.subs(x,lo))}` and `{tex(F.subs(x,hi))}`; the nonconstant line runs continuously between them. Thus inverse domain is `[{tex(bounds[0])},{tex(bounds[1])}]`, and inverse range is original domain `[{lo},{hi}]`. A negative slope reverses endpoint order, not their inclusion.',coverage='Increasing/decreasing lines, integer/fractional slope, bounded endpoints and reordered ranges.')
for A,B in [(2,-1),(-1,3),(3,-2),(s.Rational(1,2),2),(-2,-1)]:
 F=A*x+B;inv=(x-B)/A;excluded=-B/A;eq(F.subs(x,inv),x)
 add('distinguish-inverse-from-reciprocal',fr'For `f(x)={tex(F)}`, give `f^{{-1}}(x)` and `1/f(x)`, with their domains.',fr'To find the inverse, solve `y={tex(F)}` for the old input, then rename it: `f^{{-1}}(x)={tex(inv)}`. A nonconstant linear function has all real outputs, so the inverse domain is `\mathbb R`.',fr'The reciprocal is `1/f(x)=1/({tex(F)})`. Its denominator vanishes at `{tex(excluded)}`, so its domain is `\mathbb R\setminus\{{{tex(excluded)}\}}`. This operation takes the reciprocal of an output rather than undoing the input/output assignment.',coverage='Both slope signs, fractional slopes, distinct inverse/reciprocal domains and rules.')
for A,H,K in [(1,1,1),(2,-1,3),(s.Rational(1,2),1,-2),(-1,-2,2),(-2,0,-1)]:
 inv=H+s.sqrt((x-K)/A);domain=fr'[{K},\infty)' if A>0 else fr'(-\infty,{K}]'
 add('select-the-positive-square-root-branch',fr'Find the inverse, its domain and its range for `f(x)={tex(A*(x-H)**2+K)}` restricted to `x\ge{H}`.',fr'Solve `y={tex(A*(x-H)**2+K)}` for the old input. After subtracting `{K}` and dividing by `{tex(A)}`, `({tex(x-H)})^2=(y-({K}))/({tex(A)})`. The original branch has `x-{H}\ge0`, so choose only the positive square root.',fr'Thus `f^{{-1}}(x)={tex(inv)}`. The original range is `{domain}`, giving the inverse domain. The original domain becomes inverse range `[{H},\infty)`. The chosen plus branch is justified by the domain restriction even when a is negative.',coverage='Positive/negative quadratic scale and signed vertices; positive-root branch with the correct original range.')
for pts in [[(-2,-1),(0,2),(3,4)],[(-1,4),(1,2),(2,-1)],[(0,-2),(1,1),(3,2)],[(-3,3),(-1,0),(2,-2)],[(-2,0),(0,1),(2,4)]]:
 inv=sorted((v,u) for u,v in pts);fig=point_graph(pts,label='One-to-one piecewise-linear function with closed endpoints')
 add('reflect-an-actual-graph-across-y-x',fr'The function consists exactly of the shown closed segments. Give the inverse vertices in increasing input order, and its domain and range. {fig}',fr'Reflect across `y=x` by swapping the coordinates of every vertex. Sort by the new input to obtain `{inv}`. The original is strictly monotone, so no inverse input receives two heights.',fr'The inverse domain is `[{inv[0][0]},{inv[-1][0]}]`, the original output extent. The inverse range is `[{pts[0][0]},{pts[-1][0]}]`, the original input extent. Closed endpoints stay closed under reflection.',coverage='Increasing/decreasing one-to-one graphs and coordinate-order reversal after reflection.')

# Average rates, monotonicity, extrema and the informal derivative preview.
for pts in [[(-2,4),(0,1),(3,7)],[(-3,-1),(-1,3),(2,0)],[(0,2),(1,2),(4,-1)],[(-1,4),(2,-2),(4,2)],[(-2,0),(1,6),(5,2)]]:
 pairs=[(0,1),(1,2),(0,2)];intervals=', '.join(math_text(fr'[{pts[i][0]},{pts[j][0]}]') for i,j in pairs)
 steps=[]
 for i,j in pairs:
  u,v=pts[i];U,V=pts[j];rate=s.Rational(V-v,U-u)
  steps.append(fr'On `[{u},{U}]`, output change is `{V}-({v})={V-v}` and input change is `{U}-({u})={U-u}`, so the average rate is `{tex(rate)}`.')
 add('use-unequal-input-spacing-in-tabular-data',fr'The complete data table gives input/output pairs `{pts}`. Find the average rates on '+intervals+'.',*steps,coverage='Unequal spacings, positive/negative/zero segment rates and a full-span comparison.')
xs=[-3,-1,1,2,4]
for ys in [[0,2,2,-2,1],[3,1,1,4,2],[-2,-2,1,3,0],[0,2,-1,-1,1],[2,0,3,3,-2]]:
 pts=list(zip(xs,ys));fig=point_graph(pts,label='Four-segment closed graph with rising, falling and constant portions');groups={1:[],-1:[],0:[]}
 for i in range(4):
  sign=(ys[i+1]>ys[i])-(ys[i+1]<ys[i]);current=groups[sign]
  if current and current[-1][1]==xs[i]:current[-1]=(current[-1][0],xs[i+1])
  else:current.append((xs[i],xs[i+1]))
 def ints(v):return r'\cup'.join(fr'({u},{w})' for u,w in v) or r'\varnothing'
 add('partition-the-domain-into-increasing-decreasing-and-constant-portions',fr'Give the open intervals of increase, decrease and constancy for the shown graph, whose domain includes both endpoints. {fig}','Read the segments from left to right. A positive change in height over a positive run means increasing; a negative height change means decreasing; no height change means constant. Merge adjacent portions with the same behavior.',fr'Increasing: `{ints(groups[1])}`. Decreasing: `{ints(groups[-1])}`. Constant: `{ints(groups[0])}`. Use open input intervals as requested; breakpoints identify where the behavior changes.',coverage='Flat portion in different positions and merging adjacent rising portions into one interval.')
for A,H,K in [(1,0,1),(-1,1,2),(2,-2,-1),(-2,2,1),(s.Rational(1,2),-1,-2)]:
 pts=[(u+H,A*v+K) for u,v in [(-3,-2),(-1,2),(1,0),(3,4)]];fig=point_graph(pts,label='Closed graph with interior local extrema and endpoint absolute extrema');localmax=pts[1] if A>0 else pts[2];localmin=pts[2] if A>0 else pts[1];absmax=max(pts,key=lambda p:p[1]);absmin=min(pts,key=lambda p:p[1])
 add('distinguish-local-from-absolute-extrema-including-endpoints',fr'For the graph, report interior local extrema and absolute extrema as values with the inputs where they occur. Treat local extrema as interior points only. {fig}',fr'At input `{tex(localmax[0])}` the graph changes from rising to falling, giving local maximum `{tex(localmax[1])}`. At input `{tex(localmin[0])}` it changes from falling to rising, giving local minimum `{tex(localmin[1])}`.',fr'Compare all marked heights and the connecting segments. The greatest attained height is `{tex(absmax[1])}` at `x={tex(absmax[0])}`; the least is `{tex(absmin[1])}` at `x={tex(absmin[0])}`. Closed endpoints count for absolute extrema even though they are excluded from the requested interior-local classification.',coverage='Both vertical orientations and scaling; local and absolute extrema at different inputs.')
for A,B,C,U in [(1,0,0,2),(2,1,-1,-1),(-1,2,3,1),(1,-2,0,-2),(s.Rational(1,2),1,2,0)]:
 F=A*x*x+B*x+C;num=s.expand(F.subs(x,a+h)-F.subs(x,a));dq=s.cancel(num/h);eq(dq,2*A*a+B+A*h);slope=2*A*U+B;yu=F.subs(x,U);tangent=s.expand(slope*x+yu-slope*U);hs=[s.Rational(-1,2),s.Rational(-1,10),s.Rational(1,10),s.Rational(1,2)];vals=[dq.subs({a:U,h:v}) for v in hs]
 add('approach-the-derivative-through-shrinking-secants',fr'For `f(x)={tex(F)}`, simplify `[f(a+h)-f(a)]/h` for `h\ne0`. At `a={U}`, evaluate for `h=-1/2,-1/10,1/10,1/2`. State the slope approached as h tends to zero and the tangent line there.',fr'Expand and subtract before dividing: `f(a+h)-f(a)={tex(num)}`. Factor out h and cancel it using `h\ne0`, leaving `{tex(dq)}`.',fr'At `a={U}`, the four exact secant slopes are `'+', '.join(tex(z) for z in vals)+fr'`. The h-term tends to zero from either side, so the slopes approach `{tex(slope)}`. The base point is `({U},{tex(yu)})`.',fr'Use `y=mx+b` with `m={tex(slope)}` and that point. Then `b={tex(yu)}-({tex(slope)})({U})={tex(yu-slope*U)}`, giving tangent `y={tex(tangent)}`. This follows shrinking secants without using a differentiation rule.',coverage='Positive/negative quadratic scale, linear term, nonzero/zero tangent slope and two-sided exact increments.')

# Exponential and logarithmic graphs: supplied curves, exact intercepts and approach sides.
for j,(base,scale) in enumerate([(2,5),(3,2),(2,3),(3,3),(2,4)]):
 formulas=[s.Integer(base)**x,scale*s.Integer(base)**x,s.Rational(1,base)**x,scale*s.Rational(1,base)**x];order=[(i+j)%4 for i in range(4)];curves=[(s.lambdify(x,formulas[idx],'math'),chr(65+i)) for i,idx in enumerate(order)]
 fig=graph(curves=curves,bounds=(-2,2,-1,max(10,scale*4+1)),label='Four actual exponential curves labeled A through D')
 matching=[]
 for idx,F in enumerate(formulas):matching.append(math_text(tex(F))+' → '+chr(65+order.index(idx)))
 add('match-four-actual-curves-by-coefficient-and-base','Match curves A–D to these four formulas: '+', '.join(math_text(tex(F)) for F in formulas)+'. '+fig,fr'At input zero, the coefficient is the height: formulas without scale have height 1, while the scaled formulas have height `{scale}`. Base `{base}>1` produces increasing curves; base `1/{base}` produces decreasing curves.', 'Use intercept and direction together. The complete matching is '+ '; '.join(matching)+'. Each pair of curves sharing an intercept is distinguished by its direction.',coverage='Growth/decay, several positive scales and bases, and changing curve-to-formula assignments.')
for base,H,K in [(2,2,3),(2,-1,-2),(3,2,-1),(2,0,-4),(3,-1,2)]:
 yi=s.Integer(base)**(-H)+K;zero=H+s.log(-K,base) if K<0 else None
 add('translate-an-exponential-graph',fr'For `y={base}^{{{tex(x-H)}}}+({K})`, give domain, range, horizontal asymptote and all intercepts.',fr'The exponential is positive for every real input, so domain is `\mathbb R` and range `({K},\infty)`. Its added constant shifts the horizontal asymptote to `y={K}`. At input zero the height is `{base}^{{{-H}}}+({K})={tex(yi)}`, so the y-intercept is `(0,{tex(yi)})`.',(fr'For a zero, require `{base}^{{{tex(x-H)}}}={-K}`. Rewriting this positive target as a base-{base} power gives `x={tex(s.simplify(zero))}`, hence x-intercept `({tex(s.simplify(zero))},0)`.' if K<0 else fr'A zero would require the positive exponential to equal `{-K}`, which is not positive. Therefore there is no x-intercept.'),coverage='Positive/negative/zero input shifts, positive/negative vertical shifts, present or absent x-intercepts.')
for base,H,K in [(2,1,1),(2,-2,-1),(3,-1,2),(3,3,-1),(2,0,0)]:
 z=H+s.Integer(base)**(-K);yi=s.log(-H,base)+K if H<0 else None
 add('analyze-a-shifted-logarithm-exactly',fr'For `y=\log_{{{base}}}({tex(x-H)})+({K})`, give domain, range, vertical asymptote, intercepts and end behavior.',fr'The argument requires `x>{H}`, so domain is `({H},\infty)` and vertical asymptote is `x={H}`. A shifted logarithm still attains every real height, so range is `\mathbb R`.',fr'For a zero, `\log_{{{base}}}({tex(x-H)})={-K}` gives `{tex(x-H)}={tex(s.Integer(base)**(-K))}`, so x-intercept is `({tex(z)},0)`. '+(fr'At input zero the height is `{tex(yi)}`, giving y-intercept `(0,{tex(yi)})`.' if H<0 else 'Zero is outside the domain, so there is no y-intercept.'),fr'As `x\to{H}^+`, the argument approaches `0^+` and y tends to `-\infty`. As `x\to\infty`, the argument and logarithm grow without bound, so y tends to `\infty`.',coverage='Signed/zero horizontal shifts, both vertical directions, fractional zeros and domain-dependent y-intercepts.')
for base,H,K in [(2,2,0),(3,1,1),(2,-1,0),(3,9,-1),(2,0,2)]:
 z=H-s.Integer(base)**(-K);yi=s.log(H,base)+K if H>0 else None
 add('track-a-reflected-log-domain-and-approach-direction',fr'For `y=\log_{{{base}}}({tex(H-x)})+({K})`, give domain, range, vertical asymptote, intercepts and end behavior.',fr'The positive-argument requirement is `{H}-x>0`, hence domain `(-\infty,{H})`. The vertical asymptote is `x={H}`, approached from the left. The range is `\mathbb R`.',fr'Set y to zero: `{H}-x={tex(s.Integer(base)**(-K))}`, giving x-intercept `({tex(z)},0)`. '+(fr'At input zero, `y={tex(yi)}`, so the y-intercept is `(0,{tex(yi)})`.' if H>0 else 'Input zero is not in the domain, so there is no y-intercept.'),fr'As `x\to{H}^-`, the argument tends to `0^+`, so `y\to-\infty`. As `x\to-\infty`, the argument grows without bound and `y\to\infty`. Reflection reverses the allowed approach direction.',coverage='Positive/zero/negative input intercept boundary and exact zeros; left-side pole approach.')

# Exponent and logarithm properties, retaining the original domains.
for n,m,p,q,D,S,A,B in [(2,3,3,2,2,6,1,0),(3,2,2,3,3,2,1,-1),(4,2,3,4,5,3,2,1),(5,3,1,2,2,5,-1,2),(2,2,-1,2,7,2,3,-1)]:
 base=m**q;power=s.Rational(p,q);value=s.Integer(m)**p;root_name={2:"square",3:"cube",4:"fourth"}[q]
 add('use-negative-and-rational-exponents',fr'Evaluate `{n**3}^{{-1/3}}` and `{base}^{{{tex(power)}}}`. Simplify `\sqrt{{{S*S*D}}}` and `\sqrt{{({tex(A*x+B)})^2}}` over the reals.',fr'The negative cube-root power is a reciprocal: `{n**3}^{{-1/3}}=1/\sqrt[3]{{{n**3}}}=1/{n}`. For the rational power, the positive {root_name} root of `{base}` is `{m}`; raise it to `{p}` to obtain `{tex(value)}`.',fr'Extract the square factor `{S*S}`: `\sqrt{{{S*S*D}}}={S}\sqrt{{{D}}}`. For an unrestricted real input a principal square root is nonnegative, so `\sqrt{{({tex(A*x+B)})^2}}=|{tex(A*x+B)}|`; omitting the absolute value would fail when the inner expression is negative.',coverage='Negative and rational powers, root extraction, signed linear input under an even radical.')
for base,m,n,p,const in [(10,3,2,4,1),(2,1,2,3,8),(s.E,3,1,2,1),(10,4,2,1,100),(3,2,1,3,9)]:
 log=lambda v: (r'\ln('+v+')') if base==s.E else (r'\log_{'+str(base)+'}('+v+')')
 result=tex(m)+' '+log('x')+'+'+tex(n)+' '+log('y')+'-'+tex(p)+' '+log('z');extra=s.log(const,base)
 if extra:result=tex(extra)+'+'+result
 add('expand-a-product-quotient-and-power',fr'For `x,y,z>0`, expand `{log(tex(const*s.Symbol("x")**m*s.Symbol("y")**n/s.Symbol("z")**p))}` into a sum and difference of logarithms.',fr'Apply the quotient rule to subtract the log of the denominator, then the product rule to split the positive numerator factors. Move powers `{m},{n},{p}` out as multipliers. The constant contributes `{tex(extra)}` because the base raised to that value equals `{const}`.',fr'The expanded expression is `{result}`. The stated positivity ensures each separated logarithm has a valid argument, so this expansion keeps the stated domain.',coverage='Different powers, natural and explicit bases, and optional exact constant factors.')
for m,n,H in [(2,-1,2),(1,2,-2),(-1,1,2),(3,-2,-1),(2,-3,3)]:
 expr=s.factor(x**m*(x-H)**n);lo=max(0,H)
 add('condense-without-losing-the-original-domain',fr'Condense `{m}\ln x+({n})\ln({tex(x-H)})` into one logarithm, and give its original domain.',fr'Both original log arguments must be positive: `x>0` and `x>{H}`, whose intersection is `x>{lo}`. Move each numerical multiplier to an exponent on its argument.',fr'Using the product rule for positive terms and quotient rule for subtracted terms gives `\ln({tex(expr)})`, with original domain `({lo},\infty)`. Do not enlarge the domain based only on the appearance of the condensed formula.',coverage='Product/quotient condensation, negative multipliers, and positive/negative shifted arguments.')
for base,c,m,n,d,k in [(6,3,4,3,5,3),(2,5,-2,3,3,2),(10,2,4,-1,7,5),(3,2,2,3,2,3),(5,3,-1,2,3,7)]:
 A=s.Integer(c)**m;B=s.Integer(c)**n
 add('use-power-and-change-of-base-properties-exactly',fr'Evaluate `\frac{{\log_{{{base}}}({tex(A)})}}{{\log_{{{base}}}({tex(B)})}}` exactly. Also rewrite `\log_{{{d}}}{k}` using natural logarithms.',fr'The arguments are powers of the common number `{c}`: the numerator becomes `{m}\log_{{{base}}}{c}` and the denominator `{n}\log_{{{base}}}{c}`. Cancel the nonzero common logarithm to get `{tex(s.Rational(m,n))}`.',fr'For the other expression, let `z=\log_{{{d}}}{k}`. Then `{d}^z={k}`, so taking natural logs gives `z\ln{d}=\ln{k}`. Therefore `\log_{{{d}}}{k}=\ln{k}/\ln{d}` exactly.',coverage='Positive/negative power exponents, simple fractional ratios, and exact change of base.')

# Exponential and logarithmic equations with exact answers and original-domain checks.
for base,I,J,A,B,C,D in [(2,3,2,1,-2,1,1),(3,2,1,1,1,1,-2),(2,1,3,2,-1,1,2),(2,2,-1,1,1,1,-2),(3,1,2,1,-3,2,1)]:
 denom=I*A-J*C;assert denom
 root=s.Rational(J*D-I*B,denom);eq(I*(A*root+B),J*(C*root+D))
 add('rewrite-different-bases-as-powers-of-one-base',fr'Solve `({tex(s.Integer(base)**I)})^{{{tex(A*x+B)}}}=({tex(s.Integer(base)**J)})^{{{tex(C*x+D)}}}` exactly over the reals.',fr'Both bases are powers of `{base}`. Rewrite as `{base}^{{{tex(I*(A*x+B))}}}={base}^{{{tex(J*(C*x+D))}}}`. This valid base is one-to-one, so equate exponents.',fr'Equating exponents gives `{tex(I*(A*x+B))}={tex(J*(C*x+D))}`. The resulting linear equation has coefficient `{denom}` on x and constant difference `{J*D-I*B}`, giving `x={tex(root)}`. Substituting it makes both original sides powers of `{base}` with exponent `{tex(I*(A*root+B))}`, verifying the solution.',coverage='Integer/fractional solutions, signed exponent coefficients and a reciprocal base.')
for base,A,L,B,K,T in [(2,3,1,0,0,s.Integer(11)),(3,2,2,-1,1,s.Integer(5)),(s.E,4,2,0,5,s.Rational(9,4)),(2,2,-1,1,-3,s.Rational(3,2)),(s.E,3,-2,1,2,s.Integer(5))]:
 F=A*base**(L*x+B)+K;rhs=A*T+K;root=s.simplify((s.log(T)/s.log(base)-B)/L)
 add('write-an-exact-logarithmic-solution',fr'Solve `{tex(F)}={tex(rhs)}` exactly over the reals.',fr'Subtract `{K}` and divide by `{A}` to isolate `({tex(base)})^{{{tex(L*x+B)}}}={tex(T)}`. The target is positive, so taking logarithms is valid.',fr'Natural logs give `({tex(L*x+B)})\ln({tex(base)})=\ln({tex(T)})`. Isolate x: `x=(\ln({tex(T)})/\ln({tex(base)})-({B}))/({L})={tex(root)}`. Substitution makes the isolated exponential exactly `{tex(T)}`, and rebuilding the left side gives `{tex(rhs)}`. No decimal logarithm is needed.',coverage='Shifted/scaled exponentials, negative exponent coefficient, natural or integer base and fractional target.')
for U,V,base,power in [(3,-1,3,1),(4,-1,2,2),(2,-2,2,2),(9,-3,3,3),(8,-2,2,4)]:
 D=U+V;N=-U*V;assert base**power==N
 add('product-property-leading-to-a-quadratic-and-domain-rejection',fr'Solve `\log_{{{base}}}x+\log_{{{base}}}({tex(x-D)})={power}` over the reals.',fr'Both arguments must be positive, so the original domain is `x>{D}`. Combine logs and convert to exponential form: `x({tex(x-D)})={base}^{power}={N}`.',fr'Rearrange and factor: `({tex(x-U)})({tex(x-V)})=0`, giving candidates `{U}` and `{V}`. Only `{U}` lies in the original domain. Its arguments are `{U}` and `{U-D}`, positive with product `{N}`, so the original log sum is `{power}`. The solution set is `\{{{U}\}}`.',coverage='Different bases and shifts; one excluded negative root and one checked positive root.')
for U,V,base in [(3,-1,5),(2,-1,2),(3,-2,3),(1,-3,2),(2,-3,10)]:
 A=U+V;B=-U*V;assert U>0 and V<0;eq(U*U,A*U+B)
 domain='x>0' if A>0 else fr'0<x<{tex(s.Rational(-B,A))}'
 add('power-property-and-domain-rejection',fr'Solve `2\log_{{{base}}}x=\log_{{{base}}}({tex(A*x+B)})` over the reals.',fr'The original arguments require `x>0` and `{tex(A*x+B)}>0`, giving domain `{domain}`. Use the power rule to rewrite the left side as `\log_{{{base}}}(x^2)`. Equal same-base logs then require `x^2={tex(A*x+B)}`.',fr'Factor the resulting quadratic: `({tex(x-U)})({tex(x-V)})=0`. Reject candidate `{V}` because the original log of x is undefined there. Candidate `{U}` is allowed, and the right argument is `{U*U}`, so `2\log_{{{base}}}{U}=\log_{{{base}}}({U*U})` checks it. The solution set is `\{{{U}\}}`.',coverage='Positive/negative linear right argument coefficients; lower-only and bounded original domains.')


def main():
 root=Path(__file__).resolve().parents[1]
 path=root/'master-documents/math101/planning-questions.json'
 data=json.loads(path.read_text())
 expected={t['slug'] for v in data['topics'].values() for t in v['test_types']}
 assert set(BANK)==expected,(expected-set(BANK),set(BANK)-expected)
 for topic in data['topics'].values():
  for kind in topic['test_types']:
   authored=BANK[kind['slug']]
   assert len(authored)==5,(kind['slug'],len(authored))
   original=kind['examples'][0]
   assert isinstance(original,int),'Keep the original planned-example reference first.'
   kind['examples']=[original,*authored]
 data['description']='Fully explained Essential Takeaways and potential test-question types. Each type retains its original one-based planned-example reference and adds five authored, worked variants with coverage notes.'
 path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 print(fr'Generated {sum(map(len,BANK.values()))} worked companions for {len(BANK)} test types; {checks} exact algebra checks; {graph_id} SVG graphs.')

if __name__=='__main__':main()
