# Cálculo Diferencial e Integral — Apuntes de Parcial

## 1. Límites y Continuidad
- **Límite de una función**: Valor al que se aproxima $f(x)$ cuando $x$ tiende a un punto $a$, sin importar si $f(a)$ está definida.
- **Continuidad en un punto**: Una función $f$ es continua en $x = a$ si existe $f(a)$, existe $\lim_{x \to a} f(x)$ y ambos son iguales.
- Fórmula fundamental: $\lim_{x \to 0} \frac{\sin(x)}{x} = 1$
- Indeterminación clásica: $0/0$ o $\infty/\infty$, donde no se puede evaluar directamente por sustitución.

## 2. Derivadas y Razón de Cambio
- **Derivada**: Tasa de cambio instantánea de una función respecto a su variable independiente; geométricamente es la pendiente de la recta tangente.
- Definición formal: $f'(x) = \lim_{h \to 0} \frac{f(x + h) - f(x)}{h}$
- **Regla de la cadena**: Si $y = f(g(x))$, entonces $(f \circ g)'(x) = f'(g(x)) \cdot g'(x)$
- Nota de examen: toda función derivable en un punto es continua en ese punto, pero el recíproco es falso (ejemplo: $|x|$ en $x = 0$).

## 3. Teorema del Valor Medio (TVM)
- **Teorema del Valor Medio**: Si $f$ es continua en $[a, b]$ y derivable en $(a, b)$, existe al menos un $c \in (a, b)$ tal que $f'(c) = \frac{f(b) - f(a)}{b - a}$.
- **Interpretación física**: En algún instante del intervalo, la velocidad instantánea coincide con la velocidad media.

## 4. Integrales Definidas y Teorema Fundamental del Cálculo
- **Integral definida**: Área neta bajo la curva de $f(x)$ en $[a, b]$ cuando $f$ es integrable.
- Teorema Fundamental del Cálculo: $\int_{a}^{b} f(x)\,dx = F(b) - F(a)$ donde $F'(x) = f(x)$.
- **Linealidad**: $\int_{a}^{b} (\alpha f(x) + \beta g(x))\,dx = \alpha \int_{a}^{b} f(x)\,dx + \beta \int_{a}^{b} g(x)\,dx$
