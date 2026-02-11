import cv2 as cv
import numpy as np
import math

#abrir imagen
imagen=cv.imread("00_test.bmp")
alto=imagen.shape[0]
ancho=imagen.shape[1]

#escalas
mitadImagen=(ancho//2,alto//2)
cuartoImagen=(ancho//4,alto//4)
octavoImagen=(ancho//8,alto//8)

#MAPA DE INTENSIDAD
def Intensidad(imagenNombre):
    alto=imagenNombre.shape[0]
    ancho=imagenNombre.shape[1]
    
    intensidad=[[0.0 for j in range(ancho)]for j in range(alto)]
    
    for i in range(alto):
        for j in range(ancho):
            b,g,r=imagenNombre[i,j]
            intensidad[i][j]=((float(b)+float(g)+float(r))/3.0)/255.0
    return intensidad

def redimensionarMapa(mapa,nuevo_ancho,nuevo_alto):
    mapa_red=[[0.0 for j in range(nuevo_ancho)]for j in range(nuevo_alto)]
    
    alto=len(mapa)
    ancho=len(mapa[0])
    
    for i in range(nuevo_alto):
        for j in range(nuevo_ancho):
            x=int(i*alto/nuevo_alto)
            y=int(j*ancho/nuevo_ancho)
            mapa_red[i][j]=mapa[x][y]
    return mapa_red

#MAPA COLOR
def color(imagen):
    alto=imagen.shape[0]
    ancho=imagen.shape[1]
    mapa_color = [[0.0 for j in range(ancho)] for i in range(alto)]
    
    for i in range(alto):
        for j in range(ancho):
            
            b, g, r = imagen[i, j]
            
            r /= 255.0
            g /= 255.0
            b /= 255.0
            
            R = max(0.0, r - (g + b) / 2.0)
            G = max(0.0, g - (r + b) / 2.0)
            B = max(0.0, b - (r + g) / 2.0)
            Y = max(0.0, (r + g) / 2.0 - abs(r - g) / 2.0 - b)
            
            RG = abs(R - G)
            BY = abs(B - Y)
            
            mapa_color[i][j] = RG + BY
    return mapa_color

def crearKernelGabor(imagen):
    gris = cv.cvtColor(imagen, cv.COLOR_BGR2GRAY)
    gris = gris / 255.0
    alto, ancho = gris.shape
    mapa_orientado = np.zeros((alto, ancho), dtype=np.float32)
    #Parametros de gabor
    tamaño_kernel= 31
    sigma = 5.0 #desviacion estandar
    lambd = 10.0 #longitud de onda
    gamma = 0.5 #relacion del aspecto
    psi = 0 #falso

    angulos=[0, math.pi/4, math.pi/2, 3*math.pi/4]

    for angulo in angulos:
        kernel = cv.getGaborKernel((tamaño_kernel, tamaño_kernel ), sigma, angulo, lambd, gamma, psi, ktype=cv.CV_32F)

        imgfin = cv.filter2D(gris, cv.CV_32F, kernel) #hacemos la convolucion

        #calculamos el mapa de orientacion 
        mapa_orientado += np.abs(imgfin)

        #normalizamos el mapat
    cv.normalize(mapa_orientado, mapa_orientado, 0, 1, cv.NORM_MINMAX)
    return mapa_orientado

imagen_gabor =crearKernelGabor(imagen)
imagen_buena = cv.normalize(imagen_gabor, None, 0, 255, cv.NORM_MINMAX)
imagen_buena = imagen_buena.astype(np.uint8)

def normalizacion(mapa):
    alto = len(mapa)
    ancho = len(mapa[0])

    max = -float('inf')
    min = float('inf')

    for i in range(alto):
        for j in range(ancho):
            valor = mapa[i][j]
            if valor > max: max = valor
            if valor < min : min = valor

    rango = max - min
    #evitamos el cero
    if rango == 0:
        return mapa #decimos ya esta plano
    
    #normalizamos el mapa y lo montamos
    mapa_normalizado = [[0.0 for _ in  range(ancho)] for _ in range(alto)]

    for i in range(alto):
        for j in range(ancho):
            mapa_normalizado[i][j] = (mapa[i][j]-min)/rango
    return mapa_normalizado

#hacer el promedio de los 3 mapas
def mapa_final1 (mapa_int, mapa_col, mapa_ori):
    #normalizamos los 3 mapas
    n_int = normalizacion(mapa_int)
    n_col = normalizacion(mapa_col)
    n_ori = normalizacion(mapa_ori)

    alto = len(n_int)
    ancho = len(n_int[0])

    #unimos en una sola matriz


    saliencia = np.zeros((alto, ancho), dtype=np.float32)
    #sumamos las 3
    for i in range(alto):
        for j in range(ancho):
            suma= n_int[i][j] +  n_col[i][j] + n_ori[i][j]

            saliencia[i][j] = suma / 3.0
    return saliencia




    
    
    
    
def mapa_final(imagen1,imagen2,imagen3,imagen4):
    Mapa=[[0.0 for j in range(ancho)] for i in range(alto)]
    for i in range(alto):
        for j in range(ancho):
            Mapa[i][j]=(imagen1[i][j]+imagen2[i][j]+imagen3[i][j]+imagen4[i][j])/4.0
    return Mapa


def RedimensionarImagen(img,nombre):
    return cv.resize(img,nombre)

#imagenes
imagen_mitad=RedimensionarImagen(imagen,mitadImagen)
imagen_cuarto=RedimensionarImagen(imagen,cuartoImagen)
imagen_octavo=RedimensionarImagen(imagen,octavoImagen)

#intensidad imagenes
intensidadOriginal=Intensidad(imagen)
intensidadMitad=Intensidad(imagen_mitad)
intensidadCuarto=Intensidad(imagen_cuarto)
intensidadOctavo=Intensidad(imagen_octavo)

#redimensionar mapa
M_original=redimensionarMapa(intensidadOriginal,ancho,alto)
M_mitad=redimensionarMapa(intensidadMitad,ancho,alto)
M_cuarto=redimensionarMapa(intensidadCuarto,ancho,alto)
M_octavo=redimensionarMapa(intensidadOctavo,ancho,alto)

mapaIntesidad=mapa_final(M_original,M_mitad,M_cuarto,M_octavo)

imagen_intensidad = imagen.copy()

for i in range(alto):
    for j in range(ancho):
        valor = int(mapaIntesidad[i][j] * 255)
        imagen_intensidad[i, j] = (valor, valor, valor)
        
#MAPA COLOR
Original_color=color(imagen)
Mitad_color=color(imagen_mitad)
Cuarto_color=color(imagen_cuarto)
Octavo_color=color(imagen_octavo)

M_orginal_color=redimensionarMapa(Original_color,ancho,alto)
M_mitad_color=redimensionarMapa(Mitad_color,ancho,alto)
M_cuarto_color=redimensionarMapa(Cuarto_color,ancho,alto)
M_octavo_color=redimensionarMapa(Octavo_color,ancho,alto)

mapaColor=mapa_final(M_orginal_color,M_mitad_color,M_cuarto_color,M_octavo_color)

imagen_Color = imagen.copy()

for i in range(alto):
    for j in range(ancho):
        valor = int(mapaColor[i][j] * 255)
        imagen_Color[i, j] = (valor, valor, valor)

#MAPA DE FINAL
mapa_final_saliencia = mapa_final1(mapaIntesidad, mapaColor, imagen_gabor)
mapa_visible = (mapa_final_saliencia * 255).astype(np.uint8)


cv.imwrite("MapaDeIntensidad.jpg", imagen_intensidad)
cv.imwrite("MapaDeColor.jpg", imagen_Color)
#mostrar imagenes
cv.imwrite("orginal.jpg",imagen)
cv.imwrite("cuarto.jpg",imagen_cuarto)
cv.imwrite("Mitad.jpg",imagen_mitad)
cv.imwrite("Octavo.jpg",imagen_octavo)
cv.imwrite("Gabor.jpg", imagen_buena)
cv.imwrite("Final.jpg", mapa_visible)