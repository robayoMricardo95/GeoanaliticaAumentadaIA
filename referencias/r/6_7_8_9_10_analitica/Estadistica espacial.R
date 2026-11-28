# Codigo de practica introduccion al analisis espacial ------------------------------
# 0.0 Carga de librerias ------------------------------------------------------------
remove(list = ls(all.names = T))

### Librerias para data espacial
library(sf)
library(sp)
library(geoR) ## gambia
library(rgdal) #readOGR
library(spdep) # adyacencia
library(ggspatial)

### Librerias de tratamiento de datos
library(tidyverse) # contiene la libreria stringr
library(ggrepel)

repositorio_provincias <- "C:\\Users\\rrobayo\\Documents\\Varios\\See\\CursoDatosEspaciales_16oct2023\\5. Material\\Shape File\\Provincias_Cantones_Parroquias"
repositorio_datos <- "C:\\Users\\rrobayo\\Documents\\Varios\\See\\CursoDatosEspaciales_16oct2023\\5. Material\\Data Points"
repositorio_semplades <- "C:\\Users\\rrobayo\\Documents\\Varios\\See\\CursoDatosEspaciales_16oct2023\\5. Material\\Shape File\\Semplades"
repositorio_gambia <- "C:\\Users\\rrobayo\\Documents\\Varios\\See\\CursoDatosEspaciales_16oct2023\\5. Material\\Shape File\\Gambia"

# 1.0 Curiosidades y preguntas no resueltas en clase ----------------------------------
# 1.1 hallazgo de centroides de forma corta -----------------------------------------
setwd(repositorio_semplades)
subcircuitos <- read_sf("SUBCIRCUITOS.shp") #1871
subcircuitos <- st_transform(subcircuitos, "+init=epsg:4326")
subcircuitos_Pichincha <- subcircuitos %>% filter(PROVINCIA == "PICHINCHA") 

subcircuitos_Pichincha %>% 
  ggplot()+
  geom_sf()

parroquia_inaquito <- subcircuitos_Pichincha %>% 
  filter(PARROQUIA_ == "IÑAQUITO") 

parroquia_inaquito %>% 
  ggplot() +
  geom_sf()

parroquia_inaquito_cordenadas <- 
  as.data.frame( # convetir matriz en un data.frame
    st_coordinates( # convertir en matriz a coordenadas
      st_centroid(parroquia_inaquito) # extraer centroides
    )
  )

parroquia_inaquito <- cbind(parroquia_inaquito,parroquia_inaquito_cordenadas)

parroquia_inaquito %>%   
  ggplot()+
  geom_sf()+
  geom_text(aes(X,Y,label=SUBCIRCUIT))


# Intervalos ------------------------------------------------------------------------
setwd(repositorio_provincias)

### Desagregacion espacial usada por INEC
(Provincias <- read_sf("nxprovincias.shp"))

### data delictiva
setwd(repositorio_datos)
load("Base_Delitos.RData")
base_final_urbana <- inner_join(Provincias,
                                base_final_urbana %>% 
                                  rename(DPA_PROVIN = cod_provincias)
                                ,by = "DPA_PROVIN")

(A1 <- 
    base_final_urbana %>% 
    filter(DPA_DESPRO != "GALAPAGOS") %>% 
    ggplot() +
    geom_sf(aes(fill = Delitos))+
    
    scale_fill_viridis_c(trans = "log",
                         alpha = 0.7,
                         #option = 'inferno',
                         direction = -1) + #### formato de colores
    theme_minimal() +  ### tema del grafico
    
    labs(title = 
           "Gráfico 2: Mapa de número de delitos contra la vida\npor provincia",
         fill="Número de delitos",
         x="",
         y=""
    )+ #### son los titulos 
    theme(
      axis.title.y = element_text(size = rel(1.2), angle = 90),
      axis.title.x = element_text(size = rel(1.3), angle = 0),
      axis.title = element_text(size = rel(1.7)),
      
      plot.title = element_text(size = rel(1.5)),
      axis.text = element_text(size = rel(1.5)),
      
      legend.text = element_text(size = rel(1.1)),
      legend.title = element_text(size = rel(1.1)),
      
      legend.position = c(.99, .99),
      legend.justification = c("right", "top"),
      legend.box.just = "right",
      legend.margin = margin(6, 6, 6, 6)
    ))

## hallazgo de intervalos
#install.packages("classInt")
library(classInt)
(intervalos <- classIntervals(log(base_final_urbana$Delitos),
                              # style = 
                              #   #"quantile"
                              #   "sd",
))
class(intervalos)
?classIntervals
intervalos_manuales <- c("0-1","2-5")

## error dado que no existe intervalos correspondientes
cut(log(base_final_urbana$Delitos),
    intervalos_manuales)

## genera intervalos
base_final_urbana$intervalo <-  cut(log(base_final_urbana$Delitos),
                                    intervalos$brks)


(A2 <- 
    base_final_urbana %>% 
    filter(DPA_DESPRO != "GALAPAGOS") %>% 
    ggplot() +
    geom_sf(aes(fill = intervalo))+
    theme_minimal() +  ### tema del grafico
    scale_fill_brewer(palette = "OrRd") +
    
    labs(title = 
           "Gráfico 2: Mapa de número de delitos contra la vida\npor provincia",
         fill="Número de delitos",
         x="",
         y=""
    )+ #### son los titulos 
    theme(
      axis.title.y = element_text(size = rel(1.2), angle = 90),
      axis.title.x = element_text(size = rel(1.3), angle = 0),
      axis.title = element_text(size = rel(1.7)),
      
      plot.title = element_text(size = rel(1.5)),
      axis.text = element_text(size = rel(1.5)),
      
      legend.text = element_text(size = rel(1.1)),
      legend.title = element_text(size = rel(1.1)),
      
      legend.position = c(.99, .99),
      legend.justification = c("right", "top"),
      legend.box.just = "right",
      legend.margin = margin(6, 6, 6, 6)
    ))

cowplot::plot_grid(A1,A2)


# 2.0 Clase final --->> introduccion al analisis espacial <----------------------------
# 2.1 Adyacencia y conjuntividad ------------------------------------------------------

## ejemplo general
x <- c(1,2,2,1,1)
y <- c(1,1,2,2,1)

vl1 <- cbind(x,y)
vl2 <- cbind(x-1,y+1)
vl3 <- cbind(x,y+1)
vl4 <- cbind(x+1,y+1)
vl5 <- cbind(x-1,y)
vl6 <- cbind(x+1,y)
vl7 <- cbind(x-1,y-1)
vl8 <- cbind(x,y-1)
vl9 <- cbind(x+1,y-1)

Sr1 = Polygon(vl1)
class(Sr1)
Sr2 = Polygon(vl2)
Sr3 = Polygon(vl3)
Sr4 = Polygon(vl4)
Sr5 = Polygon(vl5)
Sr6 = Polygon(vl6)
Sr7 = Polygon(vl7)
Sr8 = Polygon(vl8)
Sr9 = Polygon(vl9)

Srs1 = Polygons(list(Sr1), "s1")
Srs2 = Polygons(list(Sr2), "s2")
Srs3 = Polygons(list(Sr3), "s3")
Srs4 = Polygons(list(Sr4), "s4")
Srs5 = Polygons(list(Sr5), "s5")
Srs6 = Polygons(list(Sr6), "s6")
Srs7 = Polygons(list(Sr7), "s7")
Srs8 = Polygons(list(Sr8), "s8")
Srs9 = Polygons(list(Sr9), "s9")
SpP = SpatialPolygons(list(Srs1,Srs2,Srs3,Srs4,Srs5,Srs6,Srs7,Srs8,Srs9))

plot(SpP, col = 1:9, pbg="white")

## obtenemos las centroides de los poligonos creados
# libreria sp
xy <- coordinates(SpP)
class(xy)

# Agregar texto en los centroides
text(xy[, 1], xy[, 2], labels = 1:9, pos = 1, col = "white")

# libreria sf
xy1 <- st_as_sf(SpP)
xy1 <- st_centroid(xy1)

# library(spdep) correlaciones
## las contiguedades pueden ser encontradas por cualquier tipo de distancia
## contiguedad por distancias, utilizando la distancia euclidiana
(wd10 <- dnearneigh(xy, 
                    0, # distancia minima
                    10, # distancia maxima
                    longlat = FALSE)) # si no definimos longlat la escala esta a km

### Resumen de enlaces de adyacencia
# Neighbour list object: # nos menciona que es un objeto lista
# Number of regions: 9 # nos presenta el numero de regiones analizadas
# Number of nonzero links: 72 # presenta el numero de uniones no nulas es decir el numero de uniones totales
# Percentage nonzero weights: 88.88889 # porcentaje de poligonos que si tienen vecinos
# Average number of links: 8 # el numero promedio de enlaces 

# -->>> como se estima el percentage
# esta considera la matriz cuadrada de adyacencia 9*9 y toma en cuenta los links nozero 72
72/(9*9)
# si nosotros seguimos aumentado los links el porcentaje aumenta de nozero
# ---> matriz de ayacencia 

(wd25 <- dnearneigh(xy, 
                    0, # distancia minima
                    25 # distancia maxima
)) # si no definimos longlat la escala esta a km

## contiguedad por vecinos mas cercanos
(k2 <- knn2nb(knearneigh(xy, k=2, use_kd_tree=FALSE)))
# Neighbour list object:
# Number of regions: 9 
# Number of nonzero links: 18 
# Percentage nonzero weights: 22.22222 
# Average number of links: 2 # existen en promedio mas poligonos que tienen 2 poligonos conjuntos
# Non-symmetric neighbours list

# -->>> como se estima el percentage
# esta considera la matriz cuadrada de adyacencia 9*9 y toma en cuenta los links nozero 18
18/(9*9)
# si nosotros seguimos aumentado los links el porcentaje aumenta de nozero
# ---> matriz de ayacencia 

# por que ocupamos dos funciones
## knearneigh: nos permite encontrar la matriz de vecinos mas cercanos
(k4_1 <- knearneigh(xy, k=2, use_kd_tree=FALSE))
class(k4_1)
k4_1$nn
?knearneigh
## knn2nb: transforma la matriz en una lista de vecinos mas cercanos que luego la utilizaremos en modelos
(k4 <- knn2nb(k4_1))
class(k4)
?knn2nb
summary(k4) # es claro que al tener conexiones simetricas todos sean los que mas o menos conexiones tienen
36/(9*9)

(k6 <- knn2nb(knearneigh(xy, k=6, use_kd_tree=FALSE))) 
54/(9*9)
(k8 <- knn2nb(knearneigh(xy, k=8, use_kd_tree=FALSE)))
72/(9*9)
# va retornar error
(k8 <- knn2nb(knearneigh(xy, k=9, use_kd_tree=FALSE))) # solo podemos tener el nivel maximo de poligonos como vecinos


plotit <- function(nb, lab='') {
  plot(SpP, col='gray', border='white') # contiene el area de analisis
  plot(nb, xy, add=TRUE, pch=20) # contiene la matriz de adyacencia
  text(2.5, 2.8, paste0('(', lab, ')'), cex=1.25) # titulo
}

par(mfrow=c(2, 3), mai=c(0,0,0,0))

### grficas de adyaciencia
plotit(k2, 'Torre k=2') # comparte borde
plotit(wd10, '10 km') 
plotit(wd25, '25 km')
plotit(k4, 'Alfil k=4') # comparte vertice
plotit(k6, 'k=6')
plotit(k8, 'Reina (k=8)') # comparte vertice y borde


# 2.2 Analisis de correlacion entre subcircitos delitos -----------------------------
setwd(repositorio_datos)
dir()
Delitos_Nueva <- readxl::read_xlsx("Delitos_Nueva.xlsx")

Data_Agregada <- Delitos_Nueva %>% 
  group_by(subcircuito) %>% 
  summarise(TotalDelitos = n()) %>% 
  rename(SUBCIRCUIT=subcircuito)

subcircuitos_Pichincha <- inner_join(
  subcircuitos_Pichincha,
  Data_Agregada, by="SUBCIRCUIT")

Provincias_subcir <- subcircuitos_Pichincha %>% 
  filter(!is.na(TotalDelitos))

### Subcircuitos
xy <- st_centroid(Provincias_subcir)
k3 <- knn2nb(knearneigh(xy$geometry, k=3, use_kd_tree =FALSE))
wd1 <- dnearneigh(xy, 0, 25)

plotit <- function(nb, lab='',xy) {
  plot(Provincias_subcir$geometry, col='gray', border='white')
  plot(nb, xy, add=TRUE, pch=20)
  text(2.5, 2.8, paste0('(', lab, ')'), cex=1.25)
}

dev.off()
par(mfrow=c(1, 2), mai=c(0,0,0,0))
plotit(k3, 'k=3',xy$geometry)
plotit(wd1, 'km=25',xy$geometry)

## generar nuestra primera matriz de pesos 
?nb2listw
##### no estandarizada
wrl <- nb2listw(k3, style="B") # matriz de pesos normal 
wrl$weights[1]
wrl$weights
##### estandarizada
wrl <- nb2listw(k3, style="W") # matriz de pesos estandarizada
wrl$weights[1] 
wrl$weights
dev.off()
moran.plot( Provincias_subcir$TotalDelitos, wrl)

# para hacer pruebas estadisticas de presencia de autocorrelacion
# partimos de la hipotesis nula de la ausencia y la alternativa de que existe autocorrelacion espacial
moran.test(Provincias_subcir$TotalDelitos, 
           wrl
           ,alternative = "greater" # prueba de hipotesis a dos colas
)
## p-value < 2.2e-16 significativamente pequeño que indica que existe evidencia de autcorrelacion espacial 
# Moran I statistic standard deviate = 16.215 ---  Expectation: -0.003875969 no haber autocorrelacion
### alternative hypothesis: greater
# el coeficiente de correlacion I MORAN es de 0.74, 
# se rechaza la hipotesis nula y por lo tanto existe presencia de autocorrelacion espacial

# cual es la forma correcta?
as.data.frame(Provincias_subcir[,c("TotalDelitos","SUBCIRCUIT")])
as.data.frame(st_drop_geometry(Provincias_subcir[,c("TotalDelitos","SUBCIRCUIT")]))


# 2.3 Analisis de correlacion espacial entre provincias -----------------------------
Provincias <- base_final_urbana %>% 
  filter(!(DPA_DESPRO %in% c("GALAPAGOS", "ZONA NO DELIMITADA")))

xy_Provincias <- st_centroid(Provincias)

(k3_Provincias <- knn2nb(knearneigh(xy_Provincias$geometry, k=3, use_kd_tree =FALSE))) # 13.04348
# posible combinaciones sobre el total de la matriz cuadrada 
# 69 links de 23*23 posibles 
69/(23*23)*100
(wd1_Provincias <- dnearneigh(xy_Provincias, 10, 100)) ## existen provincias sin enlaces

plotit <- function(nb, lab='',xy) {
  plot(Provincias$geometry, col='gray', border='white')
  plot(nb, xy, add=TRUE, pch=20)
  text(2.5, 2.8, paste0('(', lab, ')'), cex=1.25)
}

dev.off()
par(mfrow=c(1, 2), mai=c(0,0,0,0))
plotit(k3_Provincias, 'k=3',xy_Provincias$geometry)
plotit(wd1_Provincias, 'k=1',xy_Provincias$geometry)

## calculo con matriz de adyacencia 1
wrl <- nb2listw(k3_Provincias, style="B")
dev.off()
moran.plot( Provincias$Delitos, wrl)
moran.test(Provincias$Delitos, wrl)
Provincias <- Provincias %>% mutate(Delitoslog = log(Delitos))
plot(Provincias[,"Delitoslog"])

# al no tener matriz de adyacencia no puede calcular ningun indice
wrl <- nb2listw(wd1_Provincias, style="B")


# 2.4 Delitos Inaquito 1 vecinos y distancia mas cercanos -----------------------------------------------------
##muestras 
Delitos_Nueva <- Delitos_Nueva %>% 
  filter(
    Provincia == "PICHINCHA" & 
      subcircuito ==  "IÑAQUITO 1" &   
      delito == "ROBO A PERSONAS") %>%
  mutate(Hora = lubridate::ymd_hms(Hora)) %>% 
  filter(!is.na(Hora)) 

Delitos_Pichicha_muestra <- Delitos_Nueva %>% 
  dplyr::select(lon.new,Lat.new) 

## puntos
coordenadas <- st_point(
  matrix(
    c(Delitos_Pichicha_muestra$lon.new,
      Delitos_Pichicha_muestra$Lat.new), 
    ncol = 2))

coordenadas <- st_multipoint(
  matrix(
    c(Delitos_Pichicha_muestra$lon.new,
      Delitos_Pichicha_muestra$Lat.new), 
    ncol = 2))

#### multipoint --> que sucede --> me permite trabajar con puntos
st_sfc(coordenadas)

# Transformamos a puntos simples, o "POINT"
coordenadas <- st_cast(st_sfc(coordenadas), "POINT")                  
coordenadas <- st_as_sf(coordenadas)


### adyaciencia visto para points patterns
k3 <- knn2nb(knearneigh(coordenadas$x, k=3, use_kd_tree = FALSE))
wd1 <- dnearneigh(coordenadas$x, 0, 0.0007)


plotit <- function(nb, lab='',xy) {
  plot( (subcircuitos %>% 
           filter(SUBCIRCUIT == "IÑAQUITO 1"))$geometry ,
        col='gray', border='white' )
  plot(nb, xy, add=TRUE, pch=20)
  text(2.5, 2.8, paste0('(', lab, ')'), cex=1.25)
}

plotit(k3, 'k=3',coordenadas$x)
plotit(wd1, 'distancia',coordenadas$x)

wrl <- nb2listw(k3, style="B") # matriz de pesos no estandarizados
wrl1 <- nb2listw(k3, style="W") # matriz de pesos no estandarizados
# en el caso de que todos los puntos no tengan al menos un vecino nos devolvera error

# Número de vecinos por área

Hora <- 
  Delitos_Nueva %>%
  mutate(HoraMin = (lubridate::hour(Hora))*60 + lubridate::minute(Hora)) %>%
  dplyr::pull(HoraMin)

moran.plot( Hora,
            wrl)
moran.test(Hora, wrl) ## no se rechaza la hipotesis nula de no autocorrelacion 

Delitos_Nueva[c(79,2,49,10,1,5,80,157,142,8,152),c("Hora","delito")]


# 3.0 Ejemplo de análisis -----------------------------------------------------------

setwd(repositorio_gambia)
data("gambia")
?gambia

summary(gambia)
gambia

gambia <- gambia %>% 
  mutate(vegetacion = 
           case_when(green > 25 & green <= 40.85  ~ "vegetación baja",
                     green > 40.85 & green <= 45.50 ~ "vegetación media",
                     green > 45.50 ~ "vegetación alta"))

gambia$vegetacion <- factor(gambia$vegetacion,
                            levels = c("vegetación baja",
                                       "vegetación media",
                                       "vegetación alta"), ordered = T)
table(gambia$pos,gambia$vegetacion)
Mapa_gambia <- read_sf("GAM_UTM28.shp")

Mapa_gambia <- cbind(Mapa_gambia, st_coordinates(st_centroid(Mapa_gambia)))
#### grafica general 
ggplot(Mapa_gambia)+
  geom_sf(fill="White") +  
  geom_jitter(data = gambia, aes(x,y)) + theme_minimal()

#### 6 vecinos mas cercanos
data_gambia <- 
  gambia %>% 
  filter(pos == 1) %>%  
  group_by(x,y,green,phc,vegetacion) %>% 
  summarise(malaria=n())

table(data_gambia$vegetacion)

# install.packages("caret")
bc <- caret::BoxCoxTrans(data_gambia$malaria)
malaria_ajuste <- predict(bc, data_gambia$malaria)
hist(malaria_ajuste)
shapiro.test(malaria_ajuste)
data_gambia$ajuste <- malaria_ajuste

data_vegetacion <- data_gambia %>% ungroup() %>% group_by(green) %>%
  summarise(casos=sum(malaria)) 
### grafica sin ajuste
graf_1 <- ggplot(Mapa_gambia)+
  geom_sf(fill="gray87")+
  geom_point(data = gambia, aes(x = x, y = y, color=pos,size=vegetacion)) + 
  scale_color_continuous(name="Casos positivos \n Malaria") + theme_minimal()+ 
  labs(title = "República de Gambia", subtitle = "Casos de malaria y vegetacion")

### grafica cox box
malaria_mapa <- ggplot(Mapa_gambia)+
  geom_sf(fill="gray87") +  
  geom_point(data = data_gambia, aes(x = x, y = y, 
                                     color = factor(green), size = phc)) + 
  theme_minimal() +
  scale_color_viridis_d(name = "Grado de vegetación",direction = -1)+
  scale_size_continuous(name = "Casos tratados  por centro médico",-1)+
  geom_text_repel(data = data_gambia,
                  aes(x = x, y = y,label=as.character(round(ajuste))), size=3.8)+
  labs(title = "República de Gambia", subtitle = "Casos de malaria")

malaria_espacio <-  ggplot() + geom_point(data = data_gambia, aes(x = x, y = y, 
                                                                  color = factor(green), size=phc)) + 
  theme_minimal() +
  scale_color_viridis_d(name = "Grado de vegetación",direction = -1,-1)+
  scale_size_continuous(name = "Casos tratados \n por centro médico") +
  labs(title = "República de Gambia", subtitle = "Casos de malaria")+ 
  geom_text_repel(data = data_gambia,
                  aes(x = x, y = y,label=as.character(round(ajuste))), size=3.8)

# library(cowplot)
plo_general <- cowplot::plot_grid(malaria_espacio,malaria_mapa,nrow = 2)
plo_general

plotit <- function(nb, lab='') {
  plot(Mapa_gambia$geometry, col='gray', border='white')
  plot(nb, as.matrix(data_gambia[,(1:2)]) , add=TRUE, pch=20)
  text(2.5, 2.8, paste0('(', lab, ')'), cex=1.25)
}

(k5 <- knn2nb(knearneigh(as.matrix(data_gambia[,(1:2)]), k=5, use_kd_tree =FALSE)))
plotit(k5, 'k=5')
(Wadj <- nb2mat(k5, style='B', zero.policy = TRUE))
wrl <- nb2listw(k5, style="B") 
# Número de vecinos por área
moran.plot(malaria_ajuste,wrl)
moran.test(malaria_ajuste, wrl)

remove(list = ls(all.names = T))
###------> LIMPIAMOS AREA DE TRABAJO
# 4.0 Variograma y kriging --------------------------------------------------------------
# install.packages("gstat")  # variograma
# install.packages("rworldxtra") # kriging
library(gstat)
library(raster)
library(rgdal) ## obtencion de data
library(rworldxtra)
library(sf)
library(sp)
library(tidyverse)

## Cargar los datos de meuse
data(meuse)

meuse

## Transformamos a sf #---> permite observar los datos de forma dataframe
Meuse <- st_as_sf(meuse, coords = c(1, 2), 
                  crs = "+init=epsg:28992") # CRS convertimos la base
Meuse
class(Meuse)
view(Meuse)

## Transformamos a SpatialPoints **libreria sp** ---> trabajar con modelos y analisis espaciales
coordinates(meuse) = ~x + y ## definimos coordenadas
proj4string(meuse) <- CRS("+init=epsg:28992") # crs de Belgica, no usual 
class(meuse)


# graficamos concentración de plomo
## al ser una capa sf de puntos ahora no se necesita usar geom_point
ggplot() + 
  geom_sf(data = Meuse, # base espacial
          aes(color = lead,
              size = log(lead))) + #color de metal
  scale_color_viridis_c(alpha = 0.7  #transparencia
                        ,trans = "log"
  ) + #transformacion para controlar dispersion
  theme_minimal()

# otra variable
# ggplot() + 
#   geom_sf(data = Meuse, # base espacial
#           aes(color = zinc, size = log(zinc))) + #color de metal
#   scale_color_viridis_c(alpha = 0.7  #transparencia
#                         #,trans = "log"
#   ) + #transformacion para controlar dispersion
#   theme_minimal()


### Partimos con un semi-variograma
# Modelo nulo
## semivariograma

?variogram
plot(variogram(object = log(lead) ~ 1, # variable de interes ## ~ 1: representa a que no se quiere otra covariable
               locations = meuse, # data
               cloud = T)) # semivarianza entre todos los puntos de estudio

# Semivarianza baja: Cuando la semivarianza es baja a una cierta distancia, 
# indica que los valores en ubicaciones separadas por esa distancia tienden a ser más similares entre sí. 
# En este caso, hay menos variabilidad o disimilitud entre los valores a esa distancia.

# Semivarianza alta: Cuando la semivarianza es alta a una cierta distancia, 
# indica que los valores en ubicaciones separadas por esa distancia tienden a ser más diferentes entre sí. 
# En otras palabras, hay una mayor variabilidad o disimilitud entre los valores a esa distancia.

## variograma
## tratamos de explicar la semivarianza de la variable
L_vgm_null <- variogram(log(lead) ~ 1, # modelamiento de varigama nulo 
                        # utilizamos log para evitar valores negativos en prediccion
                        meuse) %>%  # data espacial
  mutate(Modelo = "Nulo")
L_vgm_null ## vemos como se agrupan las semivarianzas a una dada distancia h (dist)

## conforme exista mayor distancia mayor sera la semivarianza
## es decir, mas diferentes seran los puntos entre si
## llega a un valor maximo donde las diferencias entre puntos deja de ser explicado por las distancias
## es donde se aplana la curva
## depende de otras variables como: temperatura, cercania al agua, etc.

ggplot(L_vgm_null, aes(x = dist, y = gamma)) + 
  geom_point() + 
  geom_smooth(se = F)+
  theme_minimal()

## ordenamos los datos para poder encontrar el Sill
## tambien encontrar el rango
## y el nuget distancia minima y variacion minima --> en este punto se esperaria ver que los datos
## son bastante similares

L_vgm_null %>% arrange(desc(gamma))

ggplot(L_vgm_null, aes(x = dist, y = gamma)) + 
  geom_point() + 
  geom_smooth(se = F)+
  geom_hline(yintercept=0.6253271)+ # valor Sill
  geom_vline(xintercept =  1117.86235)+ # valor Range
  #geom_hline(yintercept=0.1234479)+ # valor nuget
  theme_minimal()

# sill: Es el valor en el que la semivariancia converge, 
#       y conceptualmente las similaridades o diferencias entre puntos en el espacio dejan de ser explicadas por la distancia.
# Range: Distancia a la que el modelo se aplana por primera vez.
# nuget: Cuando se supera el valor de rango la autocorrelación espacial tiende a converger a ser nula, 
# se tiene que los datos recogidos en una serie de puntos son independientes entre sí y no se afectan mutuamente, 
# si que tenga influencia de la distancia.


# Modelo espacial
## tomamos a la posicion como variables que pueden explicar la varianza
## al tomar estas variables, si estas explican parte de la varianza esta se reducira
## podemos verlo en el grafico
L_vgm_Spat <- variogram(log(lead) ~ x + y, # distancias 
                        meuse) %>%  mutate(Modelo = "Espacial") # va variando gama

ggplot(L_vgm_Spat, aes(x = dist, y = gamma)) + 
  geom_point() + 
  geom_smooth(se = F)+
  geom_hline(yintercept= 0.45068296  )+ # valor Sill
  geom_vline(xintercept =  1117.86235)+ # valor Range
  theme_minimal()

# Modelo distancia # euclidiana
L_vgm_Dist <- variogram(log(lead) ~ dist, meuse) %>% 
  mutate(Modelo = "distancia")

## Modelo sqrt Dist # una forma de tratar la dispersion de los datos 
L_vgm_Dist_sq <- variogram(log(lead) ~ sqrt(dist), meuse) %>% 
  mutate(Modelo = "sqrt(dist)")
  
# Unir todos esos modelos
L_vgm <- list(L_vgm_Dist, L_vgm_null, L_vgm_Spat, L_vgm_Dist_sq) %>% 
  reduce(bind_rows)


# Para todos juntos
## modelo nulo explica menos de la varianza
## modelo sqrt explica mayor parte de varianza podemos utilizar este modelo para trabajar
L_vgm %>% 
  ggplot(aes(x = dist, y = gamma, group = Modelo,color = Modelo)) + 
  geom_point(size=2) + 
  geom_smooth(se =F, span = 5)+
  theme_minimal()


### Ajuste para ver el variograma
## modela o encuetra el Sill y el range esperado 
## este es un modelo no lineal por lo que tenemos que dar parametros
## para saber donde empiza el valor donde debe buscar observamos el variograma
## si no le damos un valor correcto la busqueda se va al infinito y devuelve error

(Abn_fit_null <- fit.variogram(L_vgm_null, # variograma encontrado
                               model = vgm(1, # sill # partir calculando con valor 1
                                           # "Sph", # modelo esferico
                                           "Exp",
                                           700, #distancia  # partir calculando con valor 700
                                           1))) # nuget  # partir calculando con valor 1
# model     psill    range
# Nug    0.05156329   0.0000 # modelo nuget
# Sph    0.51530785 965.1583 # modelo espferico 

?vgm

# los valores son distintos
# model      psill    range
# Nug     0.01008302   0.0000
# Exp     0.62799564 491.2985

ggplot(L_vgm_null, aes(x = dist, y = gamma)) + 
  geom_point() + 
  geom_smooth(se = F)+
  ####### modelo 1 sin covariables
  geom_hline(yintercept=0.6253271)+ # valor Sill
  geom_vline(xintercept =  1117.86235)+ # valor Range
  #geom_hline(yintercept=0.1234479)+ # valor nuget
  ########## modelo 2 modelo recomendado sin covariables
  geom_hline(yintercept= (0.5153078+0.05156329) )+ # valor Sill
  geom_vline(xintercept =  965.1583)+ # valor Range
  theme_minimal()

### espacial 
Abn_fit_Spat <- fit.variogram(L_vgm_Spat, model = vgm(1, "Sph",700, 1))
### distancia
Abn_fit_Dist <- fit.variogram(L_vgm_Dist, model = vgm(1, "Sph",700, 1))
### distancia sqrt
Abn_fit_Dist_sq <- fit.variogram(L_vgm_Dist_sq, model = vgm(1,"Sph", 700, 1))


## Tenemos nuestro grid
data(meuse.grid)
### grilla de proyeccion
Meuse_Grid <- st_as_sf(meuse.grid, coords = c(1,2), crs = "+init=epsg:28992")
dim(Meuse_Grid) # vemos que es el mapa de Meuse dividido en muchas partes, en este caso puntos
# podemos luego convertirlo en un raster
coordinates(meuse.grid) = ~x+y
proj4string(meuse.grid) <- CRS("+init=epsg:28992")

Meuse_Grid %>% 
  ggplot()+
  geom_sf()
## Modelo Kriging

## [using ordinary kriging]
Spat_pred <- krige(log(lead) ~ x+y, #modelo espacial
                   meuse, # puntos de insumo 
                   meuse.grid,  # puntos donde se van a predecir
                   model = Abn_fit_Spat) %>%  # modelo que se este usando varigram ajustado
  st_as_sf() %>% 
  mutate(Modelo = "Espacial")
view(Spat_pred)

## Observando predicciones

ggplot() + 
  geom_sf(data =Spat_pred, 
          aes(color = exp(var1.pred))) + # usamos exp, dado que tenemos ajustado el modelo con log
  scale_color_viridis_c(name = "Concetración lead")

## Observando varianza
## la varianza tiene que ser minima en los puntos donde tenemos informacion
## esto seria un buen analisis para saber si nuestro modelo es correcto
## existe una forma mas precisa de entontrar cual modelo es es mejor por medio de cross validation
ggplot() + 
  geom_sf(data =Spat_pred, 
          aes(color = var1.var)) + 
  scale_color_viridis_c()

