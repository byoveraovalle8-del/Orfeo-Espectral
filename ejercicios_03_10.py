
"""Implementaciones computacionales de los ejercicios 3 al 10 de Orfeo Espectral.

Los ejercicios 9 y 10 utilizan señales sintéticas de demostración; no representan
mediciones reales de un puente ni registros de un sismo específico.
"""
import numpy as np
import matplotlib.pyplot as plt

# === MEJORA V2 ===
import mejoras_orfeo as mo


def render_ejercicio(numero, st, NAVY, GOLD, CYAN, figura_a_bytes):
    st.divider()
    st.caption("Laboratorio académico · resultados reproducibles con parámetros editables")
    # === MEJORA V2: etiqueta de nivel y desarrollo paso a paso ===
    mo.banner_nivel(st, numero)
    mo.mostrar_pasos(st, numero)
    # === FIN MEJORA V2 ===
    fig = None

    if numero == 3:
        st.header("Ejercicio 3 · Transformada de Fourier de una exponencial bilateral")
        st.markdown(r"**Señal:** \(x(t)=e^{-a|t|}\), con \(a>0\).")
        a = st.slider("Parámetro de decaimiento a (s⁻¹)", 0.5, 8.0, 2.0, 0.5, key="ex3_a")
        f = np.linspace(-8, 8, 1600)
        X = 2*a/(a*a+(2*np.pi*f)**2)
        t = np.linspace(-3, 3, 1200)
        x = np.exp(-a*np.abs(t))
        st.latex(r"X(f)=\int_{-\infty}^{\infty}e^{-a|t|}e^{-i2\pi ft}\,dt"
                 r"=\frac{2a}{a^2+(2\pi f)^2}")
        c1,c2=st.columns(2)
        c1.metric("Valor X(0)", f"{2/a:.4f}")
        c2.metric("Parámetro a", f"{a:.2f} s⁻¹")
        fig,axs=plt.subplots(1,2,figsize=(11,4))
        axs[0].plot(t,x,color=NAVY,lw=2); axs[0].set_title("Señal temporal")
        axs[0].set_xlabel("Tiempo (s)"); axs[0].set_ylabel("x(t)")
        axs[1].plot(f,X,color=CYAN,lw=2); axs[1].fill_between(f,X,color=CYAN,alpha=.15)
        axs[1].set_title("Transformada de Fourier")
        axs[1].set_xlabel("Frecuencia (Hz)"); axs[1].set_ylabel("X(f)")
        for ax in axs: ax.grid(alpha=.25)
        st.write("**Interpretación:** la señal es par y positiva; su transformada también es real, par y presenta un máximo en frecuencia cero. Al aumentar a, la señal decae más rápido y su espectro se ensancha.")
        st.latex(r"\text{Par de transformada: } e^{-a|t|}\;\longleftrightarrow\;\frac{2a}{a^2+(2\pi f)^2}")

    elif numero == 4:
        st.header("Ejercicio 4 · Linealidad y desplazamiento temporal")
        cA1, cA2, cf0, ct0 = st.columns(4)
        A1 = cA1.slider("Amplitud A₁", 0.2, 2.0, 1.0, 0.1, key="ex4_A1")
        A2 = cA2.slider("Amplitud A₂", 0.2, 2.0, 0.5, 0.1, key="ex4_A2")
        f0 = cf0.slider("Frecuencia f₀ (Hz)", 0.5, 5.0, 2.0, 0.5, key="ex4_f0")
        t0 = ct0.slider("Desplazamiento t₀ (s)", 0.0, 0.8, 0.25, 0.05, key="ex4_t0")

        st.markdown("**Propiedades demostradas**")
        st.latex(r"\mathcal{F}\{A_1 x(t) + A_2 y(t)\} = A_1 X(f) + A_2 Y(f)")
        st.latex(r"\mathcal{F}\{x(t - t_0)\} = X(f)\,e^{-i\,2\pi f t_0}")

        # Señales sintéticas y espectros FFT para observar módulo y fase.
        fs = 400.0
        dur = 2.0
        N = int(fs * dur)
        tt = np.arange(N) / fs
        x1 = A1 * np.cos(2 * np.pi * f0 * tt)
        x2 = A2 * np.sin(2 * np.pi * f0 * tt)
        z = x1 + x2
        zs = (A1 * np.cos(2 * np.pi * f0 * (tt - t0))
              + A2 * np.sin(2 * np.pi * f0 * (tt - t0)))

        Z = np.fft.rfft(z)
        Zs = np.fft.rfft(zs)
        fr = np.fft.rfftfreq(N, d=1.0 / fs)
        mag = 2.0 * np.abs(Z) / N
        mags = 2.0 * np.abs(Zs) / N
        d_fase = np.angle(Zs * np.conj(Z))

        fig, axs = plt.subplots(2, 2, figsize=(11, 6.4))
        axs[0, 0].plot(tt, x1, color=GOLD, lw=1.2, label=r"$A_1\cos(2\pi f_0 t)$")
        axs[0, 0].plot(tt, x2, color=CYAN, lw=1.2, label=r"$A_2\sin(2\pi f_0 t)$")
        axs[0, 0].plot(tt, z, color=NAVY, lw=1.8, label="z(t) combinada")
        axs[0, 0].set_title("Componentes y combinación original")
        axs[0, 0].set_xlabel("Tiempo (s)"); axs[0, 0].set_ylabel("Amplitud")
        axs[0, 0].legend()

        axs[0, 1].plot(tt, z, color=NAVY, lw=1.6, ls="--", label="z(t) original")
        axs[0, 1].plot(tt, zs, color=CYAN, lw=1.8, label=r"$z(t-t_0)$ desplazada")
        axs[0, 1].set_title(r"Desplazamiento temporal $t_0$")
        axs[0, 1].set_xlabel("Tiempo (s)"); axs[0, 1].set_ylabel("Amplitud")
        axs[0, 1].legend()

        axs[1, 0].plot(fr, mag, color=NAVY, lw=1.8, label="|Z(f)| original")
        axs[1, 0].plot(fr, mags, color=CYAN, lw=1.2, ls="--",
                       label="|Z(f)| desplazada")
        axs[1, 0].set_xlim(0, f0 + 3)
        axs[1, 0].set_title("Módulo del espectro: se conserva")
        axs[1, 0].set_xlabel("Frecuencia (Hz)"); axs[1, 0].set_ylabel("|Z(f)|")
        axs[1, 0].legend()

        banda = mag > 0.05
        axs[1, 1].plot(fr[banda], d_fase[banda], "o", color=CYAN, ms=6,
                       label=r"$\Delta\varphi$ medida en el pico")
        ft = np.linspace(0, 3.5, 200)
        axs[1, 1].plot(ft, -2 * np.pi * ft * t0, color=GOLD,
                       lw=1.6, ls="--", label=r"$-2\pi f t_0$ teórico")
        axs[1, 1].set_xlim(0, 3.5)
        axs[1, 1].set_ylim(-4.2, 1.0)
        axs[1, 1].set_title("Fase: desplazamiento lineal en frecuencia")
        axs[1, 1].set_xlabel("Frecuencia (Hz)")
        axs[1, 1].set_ylabel(r"$\Delta\varphi$ (rad)")
        axs[1, 1].legend()
        for ax in axs.flat:
            ax.grid(alpha=.25)

        st.write(
            f"**Resultado:** A₁ = {A1:.2f}, A₂ = {A2:.2f}, f₀ = {f0:.2f} Hz "
            f"y t₀ = {t0:.2f} s. La linealidad permite sumar los espectros de "
            "las componentes; el desplazamiento temporal no altera el módulo "
            "del espectro, pero introduce una fase dependiente de la frecuencia."
        )
        st.latex(r"\Delta\varphi(f)=\arg Z_s(f)-\arg Z(f)=-2\pi f t_0")
        st.info("Las señales son sinusoides sintéticas de demostración; no constituyen una medición experimental.")

    elif numero == 5:
        st.header("Ejercicio 5 · Transformada de Fourier de un pulso rectangular")
        A=st.slider("Amplitud A",0.5,3.0,1.0,0.1,key="ex5_A")
        tau=st.slider("Duración del pulso τ (s)",0.1,2.0,0.8,0.1,key="ex5_tau")
        t=np.linspace(-2,2,1600)
        x=np.where(np.abs(t)<=tau/2,A,0.0)
        f=np.linspace(-12,12,1600)
        X=A*tau*np.sinc(f*tau)
        st.latex(r"x(t)=A\,\mathrm{rect}(t/\tau)")
        st.latex(r"X(f)=A\tau\,\mathrm{sinc}(f\tau)")
        st.latex(r"\mathrm{sinc}(f\tau)=0\ \Rightarrow\ f=\pm k/\tau,\ k=1,2,3,\dots")
        st.metric("X(0) = Aτ",f"{A*tau:.4f}")
        fig,axs=plt.subplots(1,2,figsize=(11,4))
        axs[0].plot(t,x,color=NAVY,lw=2); axs[0].set_title("Pulso rectangular")
        axs[0].set_xlabel("Tiempo (s)"); axs[0].set_ylabel("x(t)")
        axs[1].plot(f,X,color=CYAN,lw=2); axs[1].fill_between(f,X,color=CYAN,alpha=.15)
        axs[1].axhline(0,color="black",lw=.6)
        axs[1].set_title("Espectro real"); axs[1].set_xlabel("Frecuencia (Hz)"); axs[1].set_ylabel("X(f)")
        for ax in axs: ax.grid(alpha=.25)
        st.write("**Interpretación:** un pulso de mayor duración concentra más su contenido espectral alrededor de cero; uno más estrecho en el tiempo presenta un espectro más ancho. La función sinc presenta lóbulos laterales y cruces por cero.")

    elif numero == 6:
        st.header("Ejercicio 6 · Transformada discreta de Fourier (DFT)")
        N=st.select_slider("Número de muestras N",options=[16,32,64,128],value=64,key="ex6_N")
        fs=st.slider("Frecuencia de muestreo (Hz)",16,128,64,8,key="ex6_fs")
        f0=st.slider("Frecuencia de la señal (Hz)",1,20,8,1,key="ex6_f0")
        n=np.arange(N); t=n/fs
        x=np.cos(2*np.pi*f0*t)
        X=np.fft.fft(x); xr=np.fft.ifft(X).real
        freq=np.fft.fftfreq(N,1/fs)[:N//2]
        mag=2*np.abs(X[:N//2])/N
        err=float(np.max(np.abs(x-xr)))
        st.latex(r"X[k]=\sum_{n=0}^{N-1}x[n]e^{-i2\pi kn/N}")
        st.latex(r"x[n]=\frac{1}{N}\sum_{k=0}^{N-1}X[k]e^{i2\pi kn/N}")
        c1,c2,c3=st.columns(3)
        c1.metric("Muestras",str(N)); c2.metric("Resolución Δf",f"{fs/N:.3f} Hz")
        c3.metric("Error máximo de reconstrucción",f"{err:.2e}")
        fig,axs=plt.subplots(2,1,figsize=(10,6))
        ml, sl, bl = axs[0].stem(t,x,basefmt=" ")
        plt.setp(ml, color=NAVY); plt.setp(sl, color=NAVY)
        axs[0].set_title("Secuencia discreta")
        axs[0].set_xlabel("Tiempo (s)"); axs[0].set_ylabel("x[n]")
        ml, sl, bl = axs[1].stem(freq,mag,basefmt=" ")
        plt.setp(ml, color=GOLD); plt.setp(sl, color=GOLD)
        axs[1].set_title("Magnitud unilateral de la DFT")
        axs[1].set_xlabel("Frecuencia (Hz)"); axs[1].set_ylabel("Amplitud")
        for ax in axs: ax.grid(alpha=.25)
        st.write(f"**Interpretación:** la DFT representa las N muestras mediante N coeficientes complejos. La transformada inversa recupera la secuencia; el error numérico calculado es {err:.2e}.")

    elif numero == 7:
        st.header("Ejercicio 7 · Muestreo, Nyquist y resolución frecuencial")
        f0=st.slider("Frecuencia de la señal (Hz)",1,20,7,1,key="ex7_f0")
        fs=st.slider("Frecuencia de muestreo fs (Hz)",4,100,20,1,key="ex7_fs")
        dur=st.slider("Duración de observación (s)",0.5,5.0,2.0,0.5,key="ex7_dur")
        N=max(2,int(fs*dur)); t=np.arange(N)/fs
        x=np.sin(2*np.pi*f0*t)
        t_dense=np.linspace(0,dur,2000)
        x_dense=np.sin(2*np.pi*f0*t_dense)
        nyq=fs/2; df=1/dur
        c1,c2,c3=st.columns(3)
        c1.metric("Frecuencia de Nyquist",f"{nyq:.2f} Hz")
        c2.metric("Resolución Δf",f"{df:.3f} Hz")
        c3.metric("Número de muestras",str(N))
        st.latex(r"f_s \geq 2 f_0\ \text{(Nyquist ideal)},\ \Delta f=\frac{1}{T_{\mathrm{obs}}}")
        if fs < 2*f0: st.warning("La frecuencia de muestreo no satisface fs ≥ 2f₀: puede producirse aliasing.")
        else: st.success("Se satisface el criterio ideal de Nyquist para esta señal sinusoidal.")
        fig,ax=plt.subplots(figsize=(10,4.5))
        ax.plot(t_dense,x_dense,label="Señal continua ideal",color=NAVY,alpha=.7)
        ml, sl, bl = ax.stem(t,x,basefmt=" ",label="Muestras")
        plt.setp(ml, color=GOLD); plt.setp(sl, color=GOLD)
        ax.set_xlabel("Tiempo (s)"); ax.set_ylabel("Amplitud"); ax.set_title("Muestreo de una señal sinusoidal")
        ax.grid(alpha=.25); ax.legend()
        st.write("**Interpretación:** el criterio de Nyquist establece una condición teórica para señales limitadas en banda. En aplicaciones reales se requiere filtro antialias y una frecuencia de muestreo con margen. La resolución depende de la duración observada: Δf = 1/Tobs.")

    elif numero == 8:
        st.header("Ejercicio 8 · FFT de una señal con múltiples frecuencias")
        f1=st.slider("Componente 1 (Hz)",1,20,3,1,key="ex8_f1")
        f2=st.slider("Componente 2 (Hz)",1,30,8,1,key="ex8_f2")
        f3=st.slider("Componente 3 (Hz)",1,40,13,1,key="ex8_f3")
        fs=200.0; dur=4.0; N=int(fs*dur); t=np.arange(N)/fs
        x=1.0*np.sin(2*np.pi*f1*t)+.6*np.sin(2*np.pi*f2*t)+.3*np.sin(2*np.pi*f3*t)
        X=np.fft.rfft(x); freq=np.fft.rfftfreq(N,1/fs); amp=2*np.abs(X)/N; amp[0]/=2
        fig,axs=plt.subplots(2,1,figsize=(10,6))
        axs[0].plot(t[:400],x[:400],color=NAVY); axs[0].set_title("Señal compuesta (primeros 2 s)")
        axs[0].set_xlabel("Tiempo (s)"); axs[0].set_ylabel("Amplitud")
        axs[1].plot(freq,amp,color=CYAN); axs[1].set_xlim(0,25); axs[1].set_title("Espectro de amplitud mediante FFT")
        axs[1].set_xlabel("Frecuencia (Hz)"); axs[1].set_ylabel("Amplitud")
        for ax in axs: ax.grid(alpha=.25)
        st.latex(r"X[k]=\sum_{n=0}^{N-1}x[n]\,e^{-i2\pi kn/N}")
        st.write(f"**Componentes introducidas:** {f1} Hz, {f2} Hz y {f3} Hz. La FFT permite identificar los componentes dominantes en el espectro. La resolución de frecuencia es {fs/N:.3f} Hz.")
        st.info("Si dos componentes coinciden en frecuencia, o si la duración no contiene ciclos completos, la lectura de picos puede verse afectada por superposición o fuga espectral.")

    elif numero == 9:
        st.header("Ejercicio 9 · Análisis espectral de vibración simulada de un puente")
        f1=st.slider("Frecuencia modal 1 (Hz)",0.5,5.0,1.5,0.1,key="ex9_f1")
        f2=st.slider("Frecuencia modal 2 (Hz)",2.0,10.0,4.2,0.1,key="ex9_f2")
        fs=100.0; dur=20.0; N=int(fs*dur); t=np.arange(N)/fs
        rng=np.random.default_rng(42)
        # Respuesta sintética: dos modos amortiguados más ruido de baja amplitud.
        x=np.exp(-.06*t)*(0.8*np.sin(2*np.pi*f1*t)+.35*np.sin(2*np.pi*f2*t))+0.025*rng.normal(size=N)
        X=np.fft.rfft(x*np.hanning(N)); freq=np.fft.rfftfreq(N,1/fs); amp=2*np.abs(X)/np.sum(np.hanning(N))
        mask=(freq>0)&(freq<12)
        # === MEJORA V2: detector robusto de máximos locales (no top-2 bins) ===
        picos = mo.detectar_picos_modos(freq, amp, fmin=0.0, fmax=12.0,
                                        separacion_hz=0.30, umbral_rel=0.12)
        fpeak = [f for f, _ in picos]
        fig,axs=plt.subplots(2,1,figsize=(10,6))
        axs[0].plot(t,x,color=NAVY); axs[0].set_title("Respuesta vibratoria sintética")
        axs[0].set_xlabel("Tiempo (s)"); axs[0].set_ylabel("Amplitud relativa")
        axs[1].plot(freq[mask],amp[mask],color=CYAN); axs[1].set_title("Espectro FFT con ventana Hann")
        axs[1].set_xlabel("Frecuencia (Hz)"); axs[1].set_ylabel("Magnitud relativa")
        for f_p, a_p in picos:
            axs[1].plot(f_p, a_p, "o", color=GOLD, ms=7)
            axs[1].annotate(f"{f_p:.2f} Hz", (f_p, a_p),
                            textcoords="offset points", xytext=(6, 6), fontsize=8)
        for ax in axs: ax.grid(alpha=.25)
        st.latex(r"X_H[k]=\sum_{n=0}^{N-1}x[n]\,w[n]\,e^{-i2\pi kn/N}")
        st.latex(r"w[n]=\sin^2\!\left(\frac{\pi n}{N-1}\right)")
        st.write(f"**Frecuencias modales nominales de la simulación:** {f1:.2f} Hz y {f2:.2f} Hz.")
        st.write("**Picos detectados (máximos locales prominentes):** "
                 + ", ".join(f"{f:.2f} Hz" for f, _ in picos))
        st.warning("Este es un ejemplo sintético didáctico. No constituye diagnóstico estructural ni reemplaza mediciones, identificación modal ni evaluación profesional.")

    elif numero == 10:
        st.header("Ejercicio 10 · Análisis de una señal sísmica simulada")
        a1=st.slider("Amplitud componente baja",0.1,2.0,1.0,0.1,key="ex10_a1")
        a2=st.slider("Amplitud componente alta",0.0,1.5,0.4,0.1,key="ex10_a2")
        fs=100.0; dur=30.0; N=int(fs*dur); t=np.arange(N)/fs
        rng=np.random.default_rng(2026)
        envolvente=np.exp(-((t-12)/6)**2)
        aceleracion=envolvente*(a1*np.sin(2*np.pi*1.2*t)+a2*np.sin(2*np.pi*4.5*t))+0.025*rng.normal(size=N)
        X=np.fft.rfft(aceleracion*np.hanning(N)); freq=np.fft.rfftfreq(N,1/fs)
        amp=2*np.abs(X)/np.sum(np.hanning(N))
        fig,axs=plt.subplots(2,1,figsize=(10,6))
        axs[0].plot(t,aceleracion,color=NAVY); axs[0].set_title("Aceleración sintética (no registro real)")
        axs[0].set_xlabel("Tiempo (s)"); axs[0].set_ylabel("Aceleración relativa")
        axs[1].plot(freq,amp,color=CYAN); axs[1].set_xlim(0,12); axs[1].set_title("Espectro de amplitud")
        axs[1].set_xlabel("Frecuencia (Hz)"); axs[1].set_ylabel("Magnitud relativa")
        for ax in axs: ax.grid(alpha=.25)
        pico=freq[1:][np.argmax(amp[1:])]
        c1,c2=st.columns(2); c1.metric("Frecuencia del pico global",f"{pico:.2f} Hz")
        c2.metric("Frecuencia de muestreo",f"{fs:.0f} Hz")
        st.latex(r"a(t)=e^{-\big((t-t_c)/\sigma\big)^2}\sum_m a_m\,\sin(2\pi f_m t)+\eta(t)")
        st.write("**Interpretación:** el espectro resume el contenido frecuencial de la señal simulada. Para analizar registros reales deben conocerse la unidad, calibración, línea base, orientación, frecuencia de muestreo y procesamiento aplicado.")
        st.warning("Señal sintética creada con fines académicos. No corresponde a un acelerograma real ni permite estimar por sí sola el desempeño sísmico de una estructura.")

    if fig is not None:
        fig.tight_layout()
        imagen = figura_a_bytes(fig)
        st.pyplot(fig)
        st.download_button(
            f"Descargar gráfica del ejercicio {numero} (PNG)",
            imagen,
            file_name=f"orfeo_ejercicio_{numero:02d}.png",
            mime="image/png",
            key=f"download_ex_{numero}",
        )
        # === MEJORA V2: solución .tex y .pdf ===
        mo.descargar_solucion_tex(
            st, numero, f"Ejercicio {numero} · Orfeo Espectral",
            {"Configuración": "controles superiores de la página"},
            [r"$X[k]=\sum_{n=0}^{N-1}x[n]\,e^{-i2\pi kn/N}$"],
            notas="Señal didáctica sintética; no constituye diagnóstico estructural.",
        )
        mo.descargar_solucion_pdf(
            st, numero, f"Ejercicio {numero} · Orfeo Espectral",
            {"Configuración": "controles superiores de la página"},
            ["Desarrollo algebraico completo en el Capítulo III del informe.",
             "Espectro discreto: X[k] = suma de x[n] e^{-i 2π k n / N}."],
            figura_bytes=imagen,
        )
        # === FIN MEJORA V2 ===
        plt.close(fig)
    st.caption(f"Ejercicio {numero} de 10 · Orfeo Espectral")
