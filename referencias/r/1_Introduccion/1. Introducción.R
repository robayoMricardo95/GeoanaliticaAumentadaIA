# 0 Codigo de seguimiento de taller ---------------------------------------------------
# 0.1 Librerias a utilizarse ------------------------------------------------------------

remove(list = ls(all.names = T))


#### analisis y tratamiento de datos espaciales
# install.packages("sf")
# install.packages("sp")
# install.packages("rgdal")
# install.packages("spdep")
# install.packages("tidyverse")
# install.packages("leaflet")

### visualizacion de datos espaciales 
# install.packages("scatterplot3d")
# install.packages("plotly")
# install.packages("viridis")
# install.packages("leaflet")
# install.packages("RColorBrewer")
# install.packages("ggrepel")
# install.packages("cowplot")

##### tratamiento de texto
# install.packages("SnowballC")
# install.packages("tidytext")
# install.packages("tm")
# install.packages("widyr")

## carga de datos
# install.packages("data.table")


# install.packages("ggspatial")
# install.packages("rmapshaper")



### Librerias para data espacial
library(sf)
library(sp)
library(rgdal) #readOGR
library(spdep) # adyacencia
library(ggspatial)

### Librerias de tratamiento de datos
library(tidyverse)
library(ggrepel)
library(leaflet)

# 0.2 funciones generales -----------------------------------------------------------

tablas <- function(categoria){
  tabla1=categoria
  tabla=sort(tabla1)
  tabla.final=data.frame(Observacion = unique(tabla),
                         Frec_Abs = as.vector(table(tabla)),
                         Frec_Rel = as.vector(round(prop.table(table(tabla))*100,2)))
  
  tabla.final = arrange(tabla.final, desc(Frec_Abs))
  #tabla.final = arrange(tabla.final, Observacion)
  
  for( i in 2:length(tabla.final$Frec_Rel))
  {
    tabla.final$Frec_Rel_Acum[1]=tabla.final$Frec_Rel[1]
    tabla.final$Frec_Rel_Acum[i]=tabla.final$Frec_Rel[i]+tabla.final$Frec_Rel_Acum[i-1] 
    tabla.final$Frec_Abs_Acum[1]=tabla.final$Frec_Abs[1]
    tabla.final$Frec_Abs_Acum[i]=tabla.final$Frec_Abs[i]+tabla.final$Frec_Abs_Acum[i-1] 
    tabla.final[-5]
  }
  return(tabla.final)
}

# 1.0 Ejemplo 1 cafeterias ---------------------------------------------------------------------

nombres <- LETTERS[1:8]
longitud <- c(-78.493957, -78.492162, -78.488182, -78.485296,
              -78.4865284,-78.4875284,-78.490855,-78.4921097)
latitud <- c(-0.211751, -0.206055, -0.205250, -0.208694,
             -0.2093347,-0.2093347,-0.210689,-0.2101194)
cafeterias <- cbind(longitud, latitud)
class(cafeterias)

## generacion de numeros aleatorios

set.seed(0)
numero_cafeterias <- length(latitud)
ganancias <- round((runif(numero_cafeterias)*10)^3)
psize <- 1 + ganancias/500 ### se escalan las ganancias

## grafico basico ---------------#
plot(cafeterias, cex = psize, pch = 20, col = 'red', main = 'Ganancias') 
# añadir texto a los puntos
text(cafeterias, nombres, pos = 4)

# añadir cuadro de resumen de valores
breaks <- c(100, 250, 500, 1000)
legend.psize <- 1+breaks/500
legend("topright", legend=breaks, pch=20, pt.cex=legend.psize, col='red', bg='gray')


# Funciones nativas de R para graficar datos vectoriales  -------------------------------------
# puntos
plot(cafeterias, main='Cafeterias')
# lineas
lines(cafeterias, lwd=3, col='red')
# poligonos
polygon(cafeterias, col='blue', border='light blue') ## cobertura de cafeterías
points(cafeterias, cex=2, pch=20) ## localización de cafeterías
points(cafeterias, cex=psize, pch=20, col='red', main='Cafeterias') ## nivel de ventas

### construcción de DF 
DF_cafeterias <- data.frame(x = longitud, y = latitud, name = nombres, ganancias = ganancias)
DF_cafeterias


# 1.1 Crear un poligono cualquiera ------------------------------------------------------

POLIGONO <- data.frame(x = c(-78.493957, -78.492162, -78.488182, -78.485296,-78.4865284,
                             -78.4875284,-78.490855,-78.4921097,-78.490337, -78.493629), 
                       y = c(-0.211751, -0.206055, -0.205250, -0.208694,-0.2093347,-0.2093347,
                             -0.210689,-0.2101194,-0.210937,-0.212509))

### funciones de librería "sp"
## creaciones de un poligono
Poligono_cafeteria <- Polygon(POLIGONO) 
## creacion de una lista de poligonos
Poligono_cafeteriaLista <- Polygons(list(Poligono_cafeteria), "Poligono aletorio de cafeterias")
## creacion de un objeto espacial
SpatialData_cafeteria <- SpatialPolygons(list(Poligono_cafeteriaLista))
class(SpatialData_cafeteria)
## transformacion de sp a sf object que es un DataFrame
ShpDataFrame_cafeteria <- st_as_sf(SpatialData_cafeteria)
class(ShpDataFrame_cafeteria)
plot(ShpDataFrame_cafeteria)

### proyeccion de objeto en leaflet --- mapas dinamicos
leaflet() %>%
  addTiles() %>%
  addPolygons(data = ShpDataFrame_cafeteria, 
              color = "green",
              fillOpacity  = 0.08) %>%
  addMarkers(lng= -78.488945, 
             lat= -0.208713, 
             popup= "Poliburguers a la venta")

## convertir un poligono en dato espacial con una proyeccion
ShpDataFrame_cafeteria <- st_set_crs(ShpDataFrame_cafeteria, 
                                     "+proj=longlat +datum=WGS84 +no_defs") 

### exportar archivo espacial
guardar = "C:\\Users\\Usuario\\Desktop\\SEE\\Curso SEE 2da edicion material\\6. Resultados\\1. Introduccion"
setwd(guardar)
dir.create("Almacenamiento_shp")
setwd("C:/Users/Usuario/Desktop/SEE/Curso SEE 2da edicion material/6. Resultados/1. Introduccion/Almacenamiento_shp")
st_write(ShpDataFrame_cafeteria,"BaseShpFinal.shp",driver = "ESRI Shapefile")
cargaPunto <- st_read("BaseShpFinal.shp")
cargaPunto

remove(list = ls(all.names = T))

# 2.0 Funciones de sf ---------------------------------------------------------------
lon <- c(-78.493957, -78.492162, -78.488182, -78.4852960, 
         -78.486528, -78.487528, -78.490855, -78.4921097)
lat <- c(-0.211751, -0.206055, -0.205250, -0.208694,
         -0.2093347,-0.2093347,-0.210689,-0.2101194)

pointsC1 <- st_point(c(-78.493957, -0.211751))
class(pointsC1)

## si queremos volver a obtener la coordenada como no objeto espacial 
st_coordinates(pointsC1)
class(st_coordinates(pointsC1))
pointsC2 <- st_point(c(-78.492162, -0.206055))
pointsC3 <- st_point(c(-78.488182, -0.205250))
pointsC4 <- st_point(c(-78.4852960, -0.208694))
pointsC5 <- st_point(c(-78.486528, -0.2093347))
pointsC6 <- st_point(c(-78.487528, -0.2093347))
pointsC7 <- st_point(c(-78.490855, -0.210689))
pointsC8 <- st_point(c(-78.4921097, -0.2101194))

## falla dado que st_point solo es para generar un point no para varios
## cbind(lon, lat) es una matriz 8x8
pointsC <- st_point(cbind(lon, lat))

# graficar los puntos sfg
plot(pointsC1, main='Puntos1')
plot(pointsC2, main='Puntos2')
plot(pointsC3, main='Puntos3')
plot(pointsC4, main='Puntos4')
plot(pointsC5, main='Puntos5')
plot(pointsC6, main='Puntos6')
plot(pointsC7, main='Puntos7')
plot(pointsC8, main='Puntos8')

## multipoint 
MultpointsC1 <- st_multipoint(
  rbind(c(-78.493957, -0.211751),
        c(-78.492162, -0.206055),
        c(-78.488182, -0.205250),
        c(-78.4852960, -0.208694),
        c(-78.486528, -0.2093347),
        c(-78.487528, -0.2093347),
        c(-78.490855, -0.210689),
        c(-78.4921097, -0.2101194)))

MultpointsC2 <- st_multipoint(
  rbind(pointsC1, 
        pointsC2,
        pointsC3,
        pointsC4,
        pointsC5,
        pointsC6,
        pointsC7,
        pointsC8))

## st_multipoint: permite generar multipuntos
MultpointsC3 <- st_multipoint(cbind(lon, lat))

### las tres formas de crear los objetos espaciales son las
MultpointsC1 == MultpointsC2
MultpointsC3 == MultpointsC2

plot(MultpointsC1, main='MultiPuntos1')
## analizo como multipuntos
class(MultpointsC1)
str(MultpointsC1)
## analizo lo obtenido con coordinates
st_coordinates(MultpointsC1)
str(st_coordinates(MultpointsC1))
class(st_coordinates(MultpointsC1))

# otra forma mas rapida de hacer multipuntos
MultpointsC1 <- st_multipoint(cbind(lon,lat))

## lines
(lines1 <- st_linestring( 
  rbind(c(-78.493957, -0.211751),
        c(-78.492162, -0.206055),
        c(-78.488182, -0.205250),
        c(-78.485296,-0.208694),
        c(-78.4865284,-0.2093347),
        c(-78.4875284,-0.2093347),
        c(-78.490855,-0.210689),
        c(-78.4921097,-0.2101194)
        ,c(-78.493957, -0.211751) # lineas cerradas pero no es poligono
        
  ) ))
plot(lines1, main='Lineas1')
class(lines1)
## multlines

(lines1 <- st_multilinestring( 
  list(
    rbind(c(-78.493957, -0.211751),
          c(-78.492162, -0.206055),
          c(-78.488182, -0.205250),
          c(-78.485296,-0.208694),
          c(-78.4865284,-0.2093347),
          c(-78.4875284,-0.2093347),
          c(-78.490855,-0.210689),
          c(-78.4921097,-0.2101194)
          #,c(-78.493957, -0.211751) #multilines 
    )) ))

plot(lines1, main='Multilineas1')
class(lines1)

## Generar multilines
outer = matrix(c(0,0,10,0,10,10,0,10,0,5),ncol=2, byrow=TRUE)
par(mfrow = c(1,2))
plot(outer)
plot(st_linestring(outer))
hole1 = matrix(c(1,1,1,2,2,2,2,1,1,-5),ncol=2, byrow=TRUE); plot(hole1)
plot(st_linestring(hole1))
hole2 = matrix(c(5,5,5,6,6,6,6,5,5,4),ncol=2, byrow=TRUE) ; plot(hole2)
plot(st_linestring(hole2))
dev.off()

pts = list(outer, hole1, hole2)
(ml1 = st_multilinestring(pts))
plot(ml1, main='Multilineas1')

## poligons
poligon1 <- st_polygon((
  rbind(c(-78.493957, -0.211751),
        c(-78.492162, -0.206055),
        c(-78.488182, -0.205250),
        c(-78.485296,-0.208694),
        c(-78.4865284,-0.2093347),
        c(-78.4875284,-0.2093347),
        c(-78.490855,-0.210689),
        c(-78.4921097,-0.2101194),
        c(-78.493957, -0.211751))))

poligon1 <- st_polygon(list((
  rbind(c(-78.493957, -0.211751),
        c(-78.492162, -0.206055),
        c(-78.488182, -0.205250),
        c(-78.485296,-0.208694),
        c(-78.4865284,-0.2093347),
        c(-78.4875284,-0.2093347),
        c(-78.490855,-0.210689),
        c(-78.4921097,-0.2101194),
        c(-78.493957, -0.211751)
  ))))

poligon1
plot(poligon1, main='Poligono1')

## multipoligon
pol1 = list(outer, hole1, hole2)
pol2 = list(outer + 12, hole1 + 12)
pol3 = list(outer + 24)
## son elementos que no están cerrados y no pueden construir poligonos
mp = list(pol1,pol2,pol3) 
class(mp)
(mp1 = st_multipolygon(mp)) ## falla por ser líneas no cerradas
plot(ml1, main='Multilineas1') # existen polilineas no cerradas

## recordar que los poligonos son polilineas donde la ultima 
## se une con la primera
outer = matrix(c(0,0,10,0,10,10,0,10,0,0),ncol=2, byrow=TRUE); plot(outer)
hole1 = matrix(c(1,1,1,2,2,2,2,1,1,1),ncol=2, byrow=TRUE); plot(hole1)
hole2 = matrix(c(5,5,5,6,6,6,6,5,5,5),ncol=2, byrow=TRUE) ; plot(hole2)

pol1 = list(outer, hole1, hole2)
pol2 = list(outer + 12, hole1 + 12)
pol3 = list(outer + 24)
mp = list(pol1,pol2,pol3)
## al estar los objetos cerrados podemos tener un multipoligon
(mp1 = st_multipolygon(mp)) 
plot(mp1)

## GEOMETRY
mp1_centroid <- st_geometry(poligon1)
plot(mp1_centroid, main='GEOMETRY')

## GEOMETRYCOLLECTION 

mp1_centroid <- st_geometrycollection(list(poligon1, 
                                           pointsC1,pointsC2,pointsC3,pointsC4,
                                           pointsC5,pointsC6,pointsC7,pointsC8))
plot(mp1_centroid, main='GEOMETRYCOLLECTION')

## Transformar a un sfg a sfc
(Ecuador_poligono <- mp1_centroid)
class(Ecuador_poligono)
plot(Ecuador_poligono)

st_sfc(mp1_centroid)
class(Ecuador_poligono)
plot(Ecuador_poligono)


(Ecuador_poligono_CRS <- st_sfc(mp1_centroid, crs = 4326))
class(Ecuador_poligono_CRS)
plot(Ecuador_poligono_CRS)

## grafico de Ecuador ---> solo para ejemplo practico por ahora
repositorio_provincias <- "C:\\Users\\Usuario\\Desktop\\SEE\\Curso de Estadistica Espacial 10-12-2020\\Presentacion\\Formato1\\Material\\Shape File\\Provincias_Cantones_Parroquias"
setwd(repositorio_provincias)
### Desagregacion espacial usada por INEC
Provincias <- read_sf("nxprovincias.shp")
Provincias
Provincias %>% 
  #st_drop_geometry() %>%
  as.data.frame()

a <- st_crs(Provincias)
a$input

## cambiar el sistema de referencia WGS
Provincias <- st_transform(Provincias, crs = "+init=epsg:4326")
a <- st_crs(Provincias)
a$input
## cambiar el sistema de referencia UTM
Provincias <- st_transform(Provincias, "+init=epsg:32317")
a <- st_crs(Provincias)
a$input

## Mapa del Ecuador con provincias
Provincias %>% 
  ggplot() +
  geom_sf() 

### Nos arojará error dado que dado que no podemos gráficar una geomtría espacial
## aunque Provincias sea ya una geomtría espacial
Provincias %>% 
  ggplot() +
  geom_sf() +
  geom_sf(data = Ecuador_poligono) ## al no tener crs no puede ser proyectado en el mapa del Ecuador

Provincias %>% 
  ggplot()+
  geom_sf()+
  geom_sf(data = Ecuador_poligono_CRS)


# 3.0 Otras librerias para el tratamiento de datos espaciales -----------------------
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
Sr1@coords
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

SpP@polygons[2]
length(SpP@polygons)

### transformar de sp a sf
st_as_sf(SpP)
plot(SpP, col = 1:9, pbg="white")

xy <- coordinates(SpP)

# 4.0 Ejemplo de areas Geoestadística ---------------------------------------------------------

data("meuse")
head(meuse)
dim(meuse)
summary(meuse[,c("x","y","lead","zinc","dist.m","elev")])

db_meuse <- meuse %>% 
  select( x, y, lead, dist.m, elev, zinc) ## dplyr::select llamado por cruce de librerias 
head(db_meuse)

cor(meuse[,c("lead","dist.m","elev","zinc")], method = "pearson")

### multipuntos
data("meuse.area")
head(meuse.area)
plot(meuse.area)

## construir poligonos por medio de sp
(poligono <- Polygon(meuse.area))
(poligonos <-  Polygons(list(poligono), "rio meuse"))
(Provincias_rio <- SpatialPolygons(list(poligonos))) ## lista de poligonos

plot(Provincias_rio)
Provincias_rio <- st_as_sf(Provincias_rio) # trasformacion de sp a sf
plot(Provincias_rio)

## construir poligono por medio de sf
(poligono_sf <- st_polygon(list(meuse.area)))
class(poligono_sf)
(Provincias_rio <- st_sfc(poligono_sf)) ## lista de poligonos
class(Provincias_rio)

# grafica avanzada
Provincias_rio %>% 
  ggplot() + 
  geom_sf() + 
  geom_point(data = db_meuse, 
             aes(x,y, size=dist.m, color= lead), alpha=0.7) + 
  labs( title = "Concentración de Plomo en el Río Meuse", 
        subtitle = "Bélgica") + 
  theme_minimal()


Provincias_rio %>% 
  ggplot() + 
  geom_sf() + 
  geom_point(data=db_meuse, aes(x,y,size=elev, color= lead), alpha=0.8) + 
  labs( title = "Concentración de Plomo en el Río Meuse", 
        subtitle = "Bélgica") + 
  theme_minimal()

## etapas de grafico avanzado 
### definicion de poligono
(Poligono <- 
    Provincias_rio %>% 
    ggplot() + 
    geom_sf()) 

(Poligono_puntos <- 
    Poligono + 
    geom_point(data=db_meuse, 
               aes(x,y, # coordenadas de ubicacion
                   size=dist.m, # tamano de coordenadas 
                   color= lead), 
               alpha=0.8) )

(Poligono_puntos_Etiquetas <- 
    Poligono_puntos + 
    labs( title = "Concentración de Plomo en el Río Meuse", 
          subtitle = "Bélgica",
          caption = "Elaborado por: Sociedad Ecuatoriana de Estadistica",
          tag =  "Img 1") + # etiquetas
    theme_void() # tema de grafico
)

### Tendencia en los datos
# grafico compuesto
(x <- db_meuse %>% 
    ggplot(aes(x = x, y = lead)) +
    geom_point(color = "steelblue4", size = 2) + 
    geom_smooth(se = FALSE) +
    ggtitle("x-Coord vs lead_ajuste") + 
    theme_bw() +
    scale_y_log10())

## grafico simplificado para eje x
(x1 <- db_meuse %>% 
    ggplot(aes(x = x, y = lead)) +
    geom_point(color = "steelblue4", size = 2))
(x2 <- 
    x1 +
    scale_y_log10()) # tendencia de datos
(x3 <- 
    x2 +
    geom_smooth(se = FALSE))

x4 <- 
  x3 + 
  ggtitle("x-Coord vs lead_ajuste") + 
  theme_bw()

y <- db_meuse %>% 
  ggplot(aes(x = lead, y = y)) +
  geom_point(color = "steelblue4", size = 2) +
  geom_smooth(se = FALSE, method = "lm") + # tendencia de datos
  ggtitle("lead_ajuste vs y-Coord") + 
  theme_bw() +
  scale_x_log10()
# unir los dos graficos en uno
#install.packages("cowplot")
cowplot::plot_grid(y, x)

scatterplot3d::scatterplot3d( 
  db_meuse[,1],
  db_meuse[,2],
  db_meuse[,4]*-1,
  pch=1, 
  xlab= "x = Longitud",
  ylab="y = Latitud",
  zlab="lead_ajuste",
  color="red",
  main="Gráfico de Dispersión"
)

remove(list = ls(all.names = T))

# 5.0 Datos espaciales de ecuador -------------------------------------------------------
repositorio_provincias <- "C:\\Users\\Usuario\\Desktop\\SEE\\Curso SEE 2da edicion material\\5. Material\\Shape File\\Provincias_Cantones_Parroquias"
setwd(repositorio_provincias)

### Desagregacion espacial usada por INEC
(Provincias <- read_sf("nxprovincias.shp"))
Provincias_LatLon <- st_transform(Provincias, crs = "+init=epsg:4326") # "+init=epsg:4326"
Provincias_grados <- st_transform(Provincias_LatLon, "+init=epsg:32317") # "+init=epsg:32317"

### eliminar el componentes espacial
Provincias_grados %>% 
  st_drop_geometry()

head(Provincias)

## grafica de provincias
Provincias %>%
  ggplot() +
  geom_sf()

## grafica de provincias
Provincias %>%
  filter(DPA_DESPRO %in% c("GUAYAS","ZAMORA CHINCHIPE")) %>% #25
  ggplot() +
  geom_sf()

# para poder agregar la informacion se tiene que provincias 02, cantones 01 y parroquias 50
# carga de cantones
Cantones <- read_sf("nxcantones.shp") #224
Cantones <- st_transform(Cantones, "+init=epsg:4326")

Cantones %>% 
  filter(DPA_DESPRO %in% c("GUAYAS")) %>%   
  ggplot() +
  geom_sf()

Parroquias <- read_sf("nxparroquias.shp") #1040
Parroquias <- st_transform(Parroquias, "+init=epsg:4326")

Parroquias %>% 
  filter(DPA_DESPRO %in% c("GUAYAS","ZAMORA CHINCHIPE")) %>%   
  ggplot() +
  geom_sf()

## constitucion de codigos --> son unicos al representar poligonos unicos
provincias <- st_drop_geometry(Cantones[,c("DPA_DESPRO","DPA_PROVIN")])
provincias_unicas <- unique(provincias) %>% arrange(DPA_PROVIN) %>% as.data.frame()

as.data.frame(unique(st_drop_geometry(Cantones[,c("DPA_CANTON","DPA_DESCAN")]))) %>% 
  arrange(DPA_CANTON)

a <- as.data.frame(unique(st_drop_geometry(Parroquias[,c("DPA_PARROQ","DPA_DESPAR")]))) %>% 
  arrange(DPA_PARROQ)

### Desagregacion espacial usada por SEMPLADES
repositorio_subcircuitos <- "C:\\Users\\Usuario\\Desktop\\SEE\\Curso SEE 2da edicion material\\5. Material\\Shape File\\Semplades"
setwd(repositorio_subcircuitos)

# distritos
distritos <- read_sf("DISTRITOS.shp") #141
distritos <- st_transform(distritos, "+init=epsg:4326")

distritos %>% 
  filter(PROVINCIA == "PICHINCHA") %>% 
  ggplot() +
  geom_sf()

# circuitos
circuitos <- read_sf("CIRCUITOS.shp") # 1134
circuitos <- st_transform(circuitos, "+init=epsg:4326")

circuitos %>% 
  mutate(PROVINCIA = str_sub(COD_CIRCUI,1,2)) %>% 
  filter(PROVINCIA == "17") %>% 
  ggplot() +
  geom_sf()

# subcircuitos
subcircuitos <- read_sf("SUBCIRCUITOS.shp") #1871
subcircuitos <- st_transform(subcircuitos, "+init=epsg:4326")

subcircuitos %>% 
  filter(PROVINCIA == "PICHINCHA") %>% 
  ggplot() +
  geom_sf()
