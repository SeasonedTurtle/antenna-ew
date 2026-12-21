"""Edge-coupled (parallel-coupled) microstrip bandpass filter synthesis.

Pozar, Microwave Engineering, sec. 8.8: Chebyshev prototype -> J inverters -> Z0e/Z0o,
then Kirschning-Jansen / Garg-Bahl static coupled-microstrip model solved for (w, s).
"""
import numpy as np
from scipy.optimize import fsolve

ETA0 = 376.73


def eps_single(u, er):
    a = 1 + np.log((u**4 + (u / 52) ** 2) / (u**4 + 0.432)) / 49 + np.log(1 + (u / 18.1) ** 3) / 18.7
    b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    return (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / u) ** (-a * b)


def z_single(u, er):
    f = 6 + (2 * np.pi - 6) * np.exp(-((30.666 / u) ** 0.7528))
    return 60 * np.log(f / u + np.sqrt(1 + 4 / u**2)) / np.sqrt(eps_single(u, er))


def coupled(w, s, h, er):
    """Return (Z0e, Z0o, eps_e, eps_o) for coupled microstrip of width w, gap s on height h."""
    u, g = w / h, s / h
    ere = eps_single(u, er)
    z0 = z_single(u, er)
    v = u * (20 + g**2) / (10 + g**2) + g * np.exp(-g)
    ae = 1 + np.log((v**4 + (v / 52) ** 2) / (v**4 + 0.432)) / 49 + np.log(1 + (v / 18.1) ** 3) / 18.7
    be = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    eps_e = (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / v) ** (-ae * be)
    ao = 0.7287 * (ere - (er + 1) / 2) * (1 - np.exp(-0.179 * u))
    bo = 0.747 * er / (0.15 + er)
    co = bo - (bo - 0.207) * np.exp(-0.414 * u)
    do = 0.593 + 0.694 * np.exp(-0.562 * u)
    eps_o = ere + ((er + 1) / 2 - ere + ao) * np.exp(-co * g**do)
    q1 = 0.8695 * u**0.194
    q2 = 1 + 0.7519 * g + 0.189 * g**2.31
    q3 = 0.1975 + (16.6 + (8.4 / g) ** 6) ** -0.387 + np.log(g**10 / (1 + (g / 3.4) ** 10)) / 241
    q4 = 2 * q1 / q2 / (u**q3 * np.exp(-g) + (2 - np.exp(-g)) * u**-q3)
    z0e = z0 * np.sqrt(ere / eps_e) / (1 - z0 / ETA0 * np.sqrt(ere) * q4)
    q5 = 1.794 + 1.14 * np.log(1 + 0.638 / (g + 0.517 * g**2.43))
    q6 = 0.2305 + np.log(g**10 / (1 + (g / 5.8) ** 10)) / 281.3 + np.log(1 + 0.598 * g**1.154) / 5.1
    q7 = (10 + 190 * g**2) / (1 + 82.3 * g**3)
    q8 = np.exp(-6.5 - 0.95 * np.log(g) - (g / 0.15) ** 5)
    q9 = np.log(q7) * (q8 + 1 / 16.5)
    q10 = (q2 * q4 - q5 * np.exp(np.log(u) * q6 * u**-q9)) / q2
    z0o = z0 * np.sqrt(ere / eps_o) / (1 - z0 / ETA0 * np.sqrt(ere) * q10)
    return z0e, z0o, eps_e, eps_o


def width_50(h, er):
    return fsolve(lambda w: z_single(w[0] / h, er) - 50, [h * 1.9])[0]


def chebyshev_g(n, ripple_db):
    beta = np.log(1 / np.tanh(ripple_db / 17.37))
    gam = np.sinh(beta / (2 * n))
    a = [np.sin((2 * k - 1) * np.pi / (2 * n)) for k in range(1, n + 1)]
    b = [gam**2 + np.sin(k * np.pi / n) ** 2 for k in range(1, n + 1)]
    g = [1.0, 2 * a[0] / gam]
    for k in range(2, n + 1):
        g.append(4 * a[k - 2] * a[k - 1] / (b[k - 2] * g[-1]))
    g.append(1.0 if n % 2 else 1 / np.tanh(beta / 4) ** 2)
    return g


def design(f0, fbw, n=3, ripple=0.5, h=1.6, er=4.4, z0=50.0):
    g = chebyshev_g(n, ripple)
    J = [np.sqrt(np.pi * fbw / (2 * g[1]))]
    J += [np.pi * fbw / (2 * np.sqrt(g[k] * g[k + 1])) for k in range(1, n)]
    J += [np.sqrt(np.pi * fbw / (2 * g[n] * g[n + 1]))]
    lam0 = 299.792458 / (f0 / 1e9)  # mm
    secs = []
    for j in J:
        ze, zo = z0 * (1 + j + j**2), z0 * (1 - j + j**2)
        sol = fsolve(lambda x: [coupled(x[0], x[1], h, er)[0] - ze, coupled(x[0], x[1], h, er)[1] - zo],
                     [h * 1.5, h * 0.3])
        w, s = sol
        _, _, ee, eo = coupled(w, s, h, er)
        L = lam0 / 4 / ((np.sqrt(ee) + np.sqrt(eo)) / 2)
        secs.append(dict(J=j, Z0e=ze, Z0o=zo, w=w, s=s, L=L))
    return g, secs, width_50(h, er)


if __name__ == "__main__":
    for f0 in (0.915e9, 1.27e9, 2.44e9, 5.8e9):
        g, secs, w50 = design(f0, 0.12)
        print(f"f0 {f0/1e9} GHz  w50 {w50:.2f}")
        for s in secs:
            print("  J {J:.3f} Z0e {Z0e:.1f} Z0o {Z0o:.1f}  w {w:.2f} s {s:.3f} L {L:.2f}".format(**s))
    print(coupled(3.0, 100.0, 1.6, 4.4)[:2], z_single(3.06 / 1.6, 4.4))
