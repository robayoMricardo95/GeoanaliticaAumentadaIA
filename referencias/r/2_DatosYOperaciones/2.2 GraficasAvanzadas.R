## Librerias 
# install.packages("plotly")
# install.packages("ggrepel")

library(tidyverse)
library(plotly)
library(sf)
library(leaflet)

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


# 6.1 Carga de PONT PATTERNS --------------------------------------------------------

repositorio_provincias <- "C:\\Users\\rrobayo\\Documents\\Varios\\See\\CursoDatosEspaciales_16oct2023\\5. Material\\Shape File\\Provincias_Cantones_Parroquias"
setwd(repositorio_provincias)
dir()

Provincias <- sf::read_sf("nxprovincias.shp")
Provincias <- st_transform(Provincias, "+init=epsg:4326")

### Desagregacion espacial usada por INEC
Parroquias <- read_sf("nxparroquias.shp") #1040
Parroquias <- st_transform(Parroquias, "+init=epsg:4326")

### carga de dataPoints
setwd("C:\\Users\\rrobayo\\Documents\\Varios\\See\\CursoDatosEspaciales_16oct2023\\5. Material\\Data Points")
DELITOS <- readxl::read_xlsx("Delitos ECU.xlsx")
summary(DELITOS)

DELITOS <- DELITOS %>% mutate(Lat.new = as.numeric(latitud),
                              lon.new = as.numeric(longitud))

## ejemplo de datos fuera de los limites del Ecuador
muestra_errores <- DELITOS[1:1000,]

# grafico general con puntos sin tratar
Provincias %>% 
  filter(DPA_DESPRO != "GALAPAGOS") %>% 
  ggplot() +
  geom_sf() +
  geom_jitter(data = muestra_errores, aes(x = lon.new,y = Lat.new))
summary(muestra_errores)
options(scipen=999)
min(muestra_errores$Lat.new)
max(muestra_errores$Lat.new)
min(muestra_errores$lon.new)
max(muestra_errores$lon.new)

## ejemplo de datos dentro de los limites del Ecuador
muestra_correctos <- 
  DELITOS %>% 
  filter(
    Lat.new > -5 & Lat.new < 2 &
      lon.new > -81 & lon.new < -75
  )
summary(muestra_correctos)
dim(muestra_correctos) ## existen muy pocos datos correctos sin tratar

# graficamos puntos 
Provincias %>% 
  filter(DPA_DESPRO != "GALAPAGOS") %>% 
  ggplot() +
  geom_sf()+
  geom_jitter(data = muestra_correctos, aes(x = lon.new,y = Lat.new))


# 6.2 Limpieza de Longitud --------------------------------------------------------------

# trabajar con longitud
summary(DELITOS$lon.new) ### dispersion de datos

DELITOS$Lat.new[1:10]
DELITOS$lon.new[1:10]

DELITOS <- DELITOS %>% 
  mutate(lon.new.1 = gsub("\\.","", lon.new),
         lon.new.1 = gsub("-","", lon.new.1),
         lon.lenh = str_length(lon.new.1),
         lon.new.2 = str_sub(lon.new.1,1,2),
         lon.new.3 = str_sub(lon.new.1,3,lon.lenh),
         lon.new = paste0(lon.new.2,".",lon.new.3)) %>% 
  dplyr::select(-lon.new.1,-lon.lenh,-lon.new.2, -lon.new.3) 


DELITOS <- DELITOS %>% mutate(lon.new = paste0("-", lon.new),
                              lon.new = as.numeric(lon.new),
                              Lat.new = as.numeric(Lat.new)) 

summary(DELITOS$lon.new) ### dispersion de datos

dim(DELITOS)
DELITOS <- DELITOS %>% filter(lon.new >= -81 & lon.new <= -75)
dim(DELITOS) # se pierde 280 observaciones con relacion a longitud

summary(DELITOS$lon.new)


# 6.3 Limpieza de Latitud ---------------------------------------------------------------

## verificacion de que los puntos ubicados en determinados en dada provincia si pertenece a esta
### formato de punto en proyeccion para el plano
point_analisis <- data.frame(y = as.numeric(DELITOS$Lat.new),x=DELITOS$lon.new)   

# crear puntos espaciales para proyectarlos dentro de las areas geograficas
point_analisis <- st_as_sf(point_analisis, coords=c("x","y"), crs=st_crs(Provincias))  

## ya es un sf, se le puede unir las demas caracteristicas que se desee
point_analisis$ID.temp <- 1:length(point_analisis$geometry)
DELITOS$ID.temp <- 1:length(DELITOS$Fecha)


### provincias sobre las que se analizaran la proyeccion o pertenencia topologica
provincias.puntos <- unique(DELITOS$Provincia) 

### funcion de pertenencia de puntos a poligonos provincia
correctos <- c()
for(j in 1:length(provincias.puntos)){
  cat(j)
  # j = 2
  # extraccion de provincias homologadas para ambos documentos
  base.provincia <- DELITOS %>% filter(Provincia == provincias.puntos[j], 
                                       Lat.new >= -5.016157, Lat.new <= 1.681835)
  poligono.provincia <- Provincias %>% filter(DPA_DESPRO == provincias.puntos[j])
  
  # extraer puntos por medio de ids 
  puntos.evaluar <- point_analisis %>% filter(ID.temp %in% c(base.provincia$ID.temp))
  
  aux.dentro.polig <-
    st_intersects(puntos.evaluar$geometry, poligono.provincia, sparse = F) # si cae en el borde cae dentro
  # st_within(p, a, sparse = FALSE)[, 1] # si cae completamente dentro del poligono
  # st_disjoint() # opuesto no intersects
  # st_touches(p, a, sparse = FALSE)[, 1] # si los poligonos se tocan # no aplica
  
  dentro.polig <- puntos.evaluar[aux.dentro.polig,] #indexacion para ubicar posiciones
  dim(dentro.polig)
  correctos <- c(correctos, dentro.polig$ID.temp) #analizamos pertenecia simple
}

geo_correctos <- DELITOS %>% filter(ID.temp %in% c(correctos)) # filtrado de puntos correctos
paste0("Calidad de data: ", round(dim(geo_correctos)[1]/dim(DELITOS)[1],2)*100,"%")
summary(geo_correctos$Lat.new)

DELITOS <- DELITOS %>% filter(!(ID.temp %in% c(correctos))) ## exclusion de puntos correctos
### funcion de pertenencia de puntos a poligonos provincia


### segunda limpieza ubicar posibles ubicaciones afectadas por distintos posibles casos
geo.corregir.1 <- DELITOS %>% mutate(limpia.lat = 
                                       gsub("\\.","",as.character(Lat.new)),
                                     limpia.lat = gsub("-","",limpia.lat),
                                     limpia.lat = as.numeric(limpia.lat),
                                     ID.temp = 1:length(DELITOS$Hora) )

geo.corregir <- DELITOS %>% mutate(ID.temp = 1:length(DELITOS$Hora) )

correctos3 <- c()

for(i in 1:10)
{
  cat(i)
  if(i== 1)
  {
    ### 1.949494
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0(lat.1, ".", lat.2))
    
    point_analisis <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    point_analisis <- st_as_sf(point_analisis,coords=c("x","y"),crs=st_crs(Provincias))  
    point_analisis$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(geo.corregir.1$Provincia) 
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- Provincias %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- point_analisis %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1a <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  cat(i)
  if(i== 2)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0(0,".",lat.1, lat.2))
    
    point_analisis <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    point_analisis <- st_as_sf(point_analisis,coords=c("x","y"),crs=st_crs(Provincias))  
    point_analisis$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(geo.corregir.1$Provincia) 
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- Provincias %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- point_analisis %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1b <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  
  cat(i)
  if(i== 6)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0("-",lat.1, ".", lat.2))
    
    point_analisis <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    point_analisis <- st_as_sf(point_analisis,coords=c("x","y"),crs=st_crs(Provincias))  
    point_analisis$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(geo.corregir.1$Provincia) 
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- Provincias %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- point_analisis %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1f <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  cat(i)
  if(i== 7)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0("-0.",lat.1,lat.2))
    
    point_analisis <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    point_analisis <- st_as_sf(point_analisis,coords=c("x","y"),crs=st_crs(Provincias))  
    point_analisis$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(geo.corregir.1$Provincia) 
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- Provincias %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- point_analisis %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1g <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  
}


if(dim(rbind(geo.corregir.1a %>% filter(ID.temp %in% c(geo.corregir.1b$ID.temp)),
             geo.corregir.1a %>% filter(ID.temp %in% c(geo.corregir.1f$ID.temp)),
             geo.corregir.1a %>% filter(ID.temp %in% c(geo.corregir.1g$ID.temp)),
             
             geo.corregir.1b %>% filter(ID.temp %in% c(geo.corregir.1f$ID.temp)),
             geo.corregir.1b %>% filter(ID.temp %in% c(geo.corregir.1g$ID.temp)),
             
             geo.corregir.1f %>% filter(ID.temp %in% c(geo.corregir.1g$ID.temp))))[1]==0)
{print("NOTA: no se debe revisar problemas")}else{print("PELIGRO : existen cruces de valores// revisar")}

# 6.4 Union de resultados ultima correccion  --------------------------------------------

listo.corrcion.casos.posibles <- rbind(geo.corregir.1a,geo.corregir.1b,
                                       geo.corregir.1f,
                                       geo.corregir.1g) 

listo.corrcion.casos.posibles$Lat.new <- listo.corrcion.casos.posibles$lat.final

listo.corrcion.casos.posibles <- 
  listo.corrcion.casos.posibles %>%  
  dplyr::select(-limpia.lat,
                -lat.1, 
                -lat.leng,
                -lat.2, 
                -lat.final)
### NUEVA LIMPIEZA DE CORREGIR 
geo.corregida <- 
  geo.corregir.1 %>%
  filter(!(ID.temp %in% c(listo.corrcion.casos.posibles$ID.temp))) %>% 
  dplyr::select(-limpia.lat,
                -lat.1, 
                -lat.leng,
                -lat.2, 
                -lat.final)

geo.corregida <- rbind(geo.corregida, listo.corrcion.casos.posibles)

paste0("Porcentaje correctos: ",
       round(
         (dim(geo.corregir.1a)[1]
          +dim(geo.corregir.1b)[1]
          +dim(geo.corregir.1f)[1]
          +dim(geo.corregir.1g)[1] 
          + dim(geo_correctos)[1] ) / (dim(geo.corregida)[1]+dim(geo_correctos)[1]),2)*100,"%" )

# 6.5 Nueva base correcta ---------------------------------------------------------------
# Delitos_Nueva <- rbind(geo_correctos,listo.corrcion.casos.posibles)
Delitos_Nueva <- rbind(geo_correctos, listo.corrcion.casos.posibles)

### utilizar datos espaciales deben ser points numericos y no NAs
Delitos_Nueva <- 
  Delitos_Nueva %>% 
  mutate(Lat.new = as.numeric(Lat.new),
         lon.new = as.numeric(lon.new)) %>% 
  filter(!is.na(Lat.new) &
           !is.na(lon.new))
str(Delitos_Nueva)
summary(Delitos_Nueva$Lat.new)

# 6.6 Grafico de delitos en mapa del Ecuador ------------------------------------------
Provincias %>% 
  filter(DPA_DESPRO != "GALAPAGOS") %>% 
  ggplot() +
  geom_sf() +
  geom_jitter(data = Delitos_Nueva, 
              aes(x = lon.new, y = Lat.new)) # permite tener mas variabilidad

tabla <- tablas(Delitos_Nueva$delito)

### grafico simple
Provincias %>% 
  filter(DPA_DESPRO != "GALAPAGOS") %>% 
  ggplot() +
  geom_sf()+
  geom_jitter(data = Delitos_Nueva %>% 
                filter(delito %in% c(as.character(tabla$Observacion[1:3]))) # filtrar data de interes 
              , aes(x = lon.new, y = Lat.new, 
                    color = delito), alpha = 0.7) + # por facilidad solo se toma los 3 mas frecuentes
  facet_wrap(. ~ delito)

# install.packages("rio")
rio::export(Delitos_Nueva,"Delitos_Nueva.xlsx")

# 6.7 grafico a nivel de subcircuito sin petenencia ---------------------------------
### avanzamos en los niveles de desagregacion a nivel mapa pero aun no a nivel de subcircuito
# llamado de subcircuitos
setwd("C:/Users/rrobayo/Documents/Varios/See/CursoDatosEspaciales_16oct2023/5. Material/Shape File/Semplades")
subcircuitos <- read_sf("SUBCIRCUITOS.shp") #1871
subcircuitos <- st_transform(subcircuitos, "+init=epsg:4326")

#Provincias %>% #nivel mas alto
A <- subcircuitos %>% #nivel mas bajo o desagregado
  #filter(DPA_DESPRO != "GALAPAGOS") %>% 
  filter(PROVINCIA == "GUAYAS") %>%
  ggplot() +
  geom_sf()+
  geom_jitter(data = 
                Delitos_Nueva %>% 
                filter(delito %in% c(as.character(tabla$Observacion[1:3])),
                       Provincia == "GUAYAS") 
              , aes(x = lon.new,y = Lat.new, color = delito), alpha = 0.5) +
  theme_minimal() +  ### tema del grafico
  labs(title = "Grafico 1: Mapa de delitos en el Ecuador",
       color="Tipo de delitos",
       x="",
       y="") + #### son los titulos 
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
  ) 
# + # por facilidad solo se toma los 3 mas frecuentes
#   facet_wrap(. ~ delito)
plotly::ggplotly(A)

# library(ggmap)  

# 7.0 Paso a analisis de lattice data ----------------------------------------------------------

### provincias
Delitos_Nueva_Prov <- 
  Delitos_Nueva %>%
  group_by(Provincia) %>% 
  summarise(TotalDelitos = n())

Provincias$Provincia <- Provincias$DPA_DESPRO

#### Unir bases total de casos delictivos por poligono 
Provincias <- 
  Provincias %>%
  left_join(Delitos_Nueva_Prov,by = "Provincia")

Provincias %>% 
  filter(DPA_DESPRO != "GALAPAGOS") %>% 
  ggplot() +
  geom_sf(aes(fill = TotalDelitos))+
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
  )


# 7.1 Centro para utilizalos dentro de GGPLOT -------------------------------------------
centros <- as.data.frame(st_centroid(Provincias[,c("DPA_DESPRO","geometry")]))
centros <- centros %>% mutate(geometry = as.character(geometry),
                              geometry = gsub("\\,","",geometry),
                              geometry = gsub("\\)|","",geometry),
                              geometry = gsub("\\(|","",geometry),
                              geometry = gsub("\\c","",geometry),
                              x = str_sub(geometry,1,17),
                              y = str_sub(geometry,18,37), 
                              lon.new = as.numeric(x),
                              Lat.new = as.numeric(y))

names(centros)[1] <- "Provincia"

Provincias$centro_x <- centros$lon.new
Provincias$centro_y <- centros$Lat.new

Provincias %>% 
  filter(DPA_DESPRO != "GALAPAGOS") %>% 
  ggplot() +
  geom_sf(aes(fill = TotalDelitos))+
  
  scale_fill_viridis_c(trans = "log",
                       alpha = 0.7,
                       #option = 'inferno',
                       direction = -1) + #### formato de colores
  theme_minimal() +  ### tema del grafico
  
  geom_text(aes(x = centro_x, y =  centro_y,
                label = 
                  TotalDelitos
  ), size =5,
  col= "black",
  fontface = "bold") +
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
  )


### desagregamos mas los datos
#### Agregacion a nivel de subcircuitos
Delitos_Nueva_SubCir <- 
  Delitos_Nueva %>%
  group_by(subcircuito) %>% 
  summarise(TotalDelitos = n())

subcircuitos$subcircuito <- subcircuitos$SUBCIRCUIT

subcircuitos <- 
  subcircuitos %>%
  left_join(Delitos_Nueva_SubCir, by = "subcircuito")

# filtrar a disitntos niveles ---> al desagregar se pueden ver mas claramente los niveles de concentracion
(a <- subcircuitos %>% 
    #filter(PROVINCIA != "GALAPAGOS") %>% 
    #filter(PROVINCIA == "PICHINCHA") %>% 
    filter(PROVINCIA == "GUAYAS") %>%
    # filter(CANTON == "QUITO") %>% 
    # filter(subcircuito == "BELLAVISTA 1") %>%
    ggplot() +
    geom_sf(aes(fill = TotalDelitos))+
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

plotly::ggplotly(a)

# 8.0 Vinculo con leaflet y Open Steat Map ----------------------------------------------

### Presentacion de ponit patterns
Db_Points_Quito <- 
  Delitos_Nueva %>% 
  filter(subcircuito %in% c("IÑAQUITO 1","IÑAQUITO 2","IÑAQUITO 3","IÑAQUITO 4"
                            ,"IÑAQUITO 5","IÑAQUITO 6")) 
### muestra n=100 para que pueda funcionar rapidamente el leaflet
set.seed(2)
n = 150
muestra <- sample(Db_Points_Quito$ID.temp,size=n,replace=FALSE)

Db_Points_Quito_m <- Db_Points_Quito %>% filter(ID.temp %in% c(muestra))

#### presentacion
# puntos simples como signos GPS --> sin etiquetas
leaflet() %>%
  addTiles() %>%  
  addMarkers(lng = Db_Points_Quito_m$lon.new, 
             lat = Db_Points_Quito_m$Lat.new, 
             popup = Db_Points_Quito_m$delito)

# puntos simples como signos GPS --> con etiquetas
leaflet() %>%
  addTiles() %>%  
  addMarkers(lng= Db_Points_Quito_m$lon.new, 
             lat= Db_Points_Quito_m$Lat.new, 
             popup= paste0(str_to_sentence(Db_Points_Quito_m$delito),
                           "\nHora:", lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m$Hora)))
  )

# agregacion visual de puntos
leaflet() %>%
  addTiles() %>%  
  addMarkers(
    lng = Db_Points_Quito_m$lon.new, lat = Db_Points_Quito_m$Lat.new, 
    clusterOptions = markerClusterOptions(), # puntos agregados
    popup= paste0(str_to_sentence(Db_Points_Quito_m$delito),
                  "\nHora:", lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m$Hora)))
  )

### filtros para desarrollar capas de tipos de robos
Db_Points_Quito_m_1 <- Db_Points_Quito_m %>% filter(delito %in% c("ROBO A PERSONAS"))
Db_Points_Quito_m_2 <- Db_Points_Quito_m  %>% filter(delito %in% c("HURTO"))

leaflet() %>%
  addTiles() %>%  
  addCircleMarkers(
    lng=Db_Points_Quito_m_1$lon.new,  #--> aqui va tu info de coordenadas longitud
    lat= Db_Points_Quito_m_1$Lat.new, #--> aqui va tu info de coordenadas latitud
    radius = lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_1$Hora)), # dimension de puntos
    color = "red",
    popup= paste0(str_to_sentence(Db_Points_Quito_m_1$delito), # etiqueta
                  "\nHora:", lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_1$Hora))),
    group = "Robo a personas"
  ) %>% 
  addCircleMarkers(
    lng=Db_Points_Quito_m_2$lon.new, 
    lat= Db_Points_Quito_m_2$Lat.new, 
    radius = lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_2$Hora)), 
    color = "green",
    stroke = F,
    popup= paste0(str_to_sentence(Db_Points_Quito_m_2$delito),
                  "\nHora:", lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_1$Hora))),
    group = "Hurto"
  ) %>%
  addLayersControl(
    overlayGroups = c("Robo a personas", "Hurto"),
    options = layersControlOptions(collapsed = FALSE)
  )


# Grafico de poligonos
### Presentacion de subcircuitos

leaflet() %>%
  addTiles() %>%
  addPolygons(data = 
                subcircuitos %>% 
                filter(PROVINCIA %in% unique(subcircuitos$PROVINCIA)[1:9]),# reducimos poligonos
              popup = ~paste0(SUBCIRCUIT, "|| Total delitos: ", TotalDelitos), 
              color = "green",
              fillOpacity  = 0.09999, # controlar transparencia 
              group = "Subcircitos")

# Comenzar a poner distintas capas de informacion para ver la pertenencia de parroquias y subcircuitos
### muestra de subcircuitos
subcircuitos_Pichincha <- subcircuitos %>% filter(PROVINCIA == "PICHINCHA") 

#### dos capas
leaflet() %>%
  addTiles() %>%
  addPolygons(data = subcircuitos_Pichincha, 
              popup = ~paste0(SUBCIRCUIT, "|| Total delitos: ", TotalDelitos), 
              color = "green",
              fillOpacity  = 0.01, 
              group = "Subcircitos") %>%
  addPolygons(data = Parroquias %>% filter(DPA_DESPRO =="PICHINCHA") , 
              popup = ~ DPA_DESPAR,
              fillOpacity  = 0.01, 
              group = "Parroquias")  %>%
  addLayersControl(
    overlayGroups = c("Parroquias","Subcircitos"),
    options = layersControlOptions(collapsed = FALSE)
  )

### Subcicuitos de puntos presentados anteriormente
Db_shp_Quito <- 
  subcircuitos %>% 
  filter(SUBCIRCUIT %in% c("IÑAQUITO 1","IÑAQUITO 2","IÑAQUITO 3","IÑAQUITO 4"
                           ,"IÑAQUITO 5","IÑAQUITO 6"))

#### presentacion
leaflet() %>%
  addTiles() %>%
  addPolygons(data = Db_shp_Quito, 
              popup = ~paste0(SUBCIRCUIT, "|| Total delitos: ", TotalDelitos), 
              color = "green",
              fillOpacity  = 0.01, 
              group = "Subcircitos") %>%
  addPolygons(data = Parroquias %>% filter(DPA_DESPRO =="PICHINCHA") , ## ordenar al reves
              popup = ~ DPA_DESPAR,
              fillOpacity  = 0.01, 
              group = "Parroquias")  %>%
  addLayersControl(
    overlayGroups = c("Parroquias","Subcircitos"),
    options = layersControlOptions(collapsed = FALSE)
  )

#### presentacion al reves para dar importancia a los poligonos de subcircuitos
leaflet() %>%
  addTiles() %>%
  addPolygons(data = Parroquias %>% filter(DPA_DESPRO =="PICHINCHA") , ## ordenar al reves
              popup = ~ DPA_DESPAR,
              fillOpacity  = 0.01, 
              group = "Parroquias")  %>%
  addPolygons(data = Db_shp_Quito, 
              popup = ~paste0(SUBCIRCUIT, "|| Total delitos: ", TotalDelitos), 
              color = "green",
              fillOpacity  = 0.01, 
              group = "Subcircitos") %>%
  addLayersControl(
    overlayGroups = c("Parroquias","Subcircitos"),
    options = layersControlOptions(collapsed = FALSE)
  )


# 8.1 Mezcla de poligonos con puntos ------------------------------------------------
### library RColorBrewer
install.packages("RColorBrewer")
library(RColorBrewer)

quantile(subcircuitos_Pichincha$TotalDelitos,na.rm = T,
         probs = c(0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1))
bins <- c(0, 10, 21, 32, 51, 68, 87, 108, 172, 293, Inf)
pal <- colorBin("YlOrRd", domain = subcircuitos_Pichincha$TotalDelitos, bins = bins)


# funcion str_c 
str_c("Letter: ", letters)
# funcion str_c 

install.packages("htmltools")

subcircuitos_Pichincha %>%
  mutate(popup = str_c("<strong>", subcircuito, "</strong>",
                       "<br/>",
                       "Total delitos: ", TotalDelitos) %>% # similar al paste pero mas eficiente
           map(htmltools::HTML)) %>% # dar formato html a cada una de las obsercaones
  leaflet() %>% # se empieza a desarrollar el mapa
  addTiles() %>%
  addCircleMarkers(
    lng=Db_Points_Quito_m_1$lon.new, 
    lat= Db_Points_Quito_m_1$Lat.new, 
    radius = lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_1$Hora)),
    color = "red",
    popup= paste0(str_to_sentence(Db_Points_Quito_m_1$delito),
                  "\nHora:", lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_1$Hora))),
    group = "Robo a personas"
  ) %>% 
  addPolygons(label = ~popup,
              fillColor = ~pal(TotalDelitos),
              color = "#444444",
              weight = 1,
              smoothFactor = 0.5,
              opacity = 1.0,
              fillOpacity = 0.5,
              highlightOptions = highlightOptions(color = "white",
                                                  weight = 2,
                                                  bringToFront = TRUE), # borde de poligono
              labelOptions = labelOptions(
                style = list("font-weight" = "normal", 
                             padding = "3px 8px"),
                textsize = "15px",
                direction = "auto"
              ), # caracteres de poligono
              group = "Subcircuitos") %>%
  addLegend(pal = pal,
            values = ~TotalDelitos,
            opacity = 0.7,
            title = NULL,
            position = "bottomright") %>% # barra de colores de grafico
  addLayersControl(
    overlayGroups = c("Robo a personas","Subcircuitos"),
    options = layersControlOptions(collapsed = FALSE)
  )


#### presentacion
leaflet() %>%
  addTiles() %>%
  addCircleMarkers(
    lng=Db_Points_Quito_m_1$lon.new, 
    lat= Db_Points_Quito_m_1$Lat.new, 
    radius = lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_1$Hora)),
    color = "red",
    popup= paste0(str_to_sentence(Db_Points_Quito_m_1$delito),
                  "\nHora:", lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_1$Hora))),
    group = "Robo a personas"
  ) %>% 
  addCircleMarkers(
    lng=Db_Points_Quito_m_2$lon.new, 
    lat= Db_Points_Quito_m_2$Lat.new, 
    radius = lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_2$Hora)), 
    color = "green",
    stroke = F,
    popup= paste0(str_to_sentence(Db_Points_Quito_m_2$delito),
                  "\nHora:", lubridate::hour(lubridate::ymd_hms(Db_Points_Quito_m_1$Hora))),
    group = "Hurto"
  ) %>%
  addPolygons(data = Db_shp_Quito, 
              popup = ~SUBCIRCUIT, 
              color = "green",
              fillOpacity  = 0.01, 
              group = "Subcircitos")%>%
  addPolygons(data = Parroquias %>% filter(DPA_DESPRO =="PICHINCHA") , 
              popup = ~ DPA_DESPAR,
              fillOpacity  = 0.01, 
              group = "Parroquias") %>%
  
  addLayersControl(
    overlayGroups = c("Robo a personas", "Hurto","Parroquias","Subcircitos"),
    options = layersControlOptions(collapsed = FALSE)
  )
