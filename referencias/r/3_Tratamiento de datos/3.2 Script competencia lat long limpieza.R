#install.packages("tidyverse")
#install.packages("sf")
#install.packages("rio")
# install.packages("lwgeom")
# install.packages("lubridate")

library(tidyverse)
library(lubridate)
library(sf)
library(lwgeom)

wd1 = "C:/Users/rrobayo/Documents/Varios/See/CursoDatosEspaciales_16oct2023/5. Material/Data Points"
wd2 = "C:/Users/rrobayo/Documents/Varios/See/CursoDatosEspaciales_16oct2023/5. Material/Shape File/Provincias_Cantones_Parroquias"
setwd(wd1)

competencia.atm <- readxl::read_excel("Cajeros_2020.xlsx")
glimpse(competencia.atm)

competencia.atm$fecha1 <- as.character(competencia.atm$MES) ## --> tarea correr sobre enero
table(competencia.atm$MES)
competencia.atm <-  
  competencia.atm %>% 
  filter(fecha1 %in% c("2020-01-01","2020-02-01")) %>%
  select(-fecha1)


# limpieza por medio de factores
competencia.atm$Institución <- as.factor(competencia.atm$Institución)
levels(competencia.atm$Institución)

competencia.atm$Institución <- fct_recode(competencia.atm$Institución, 
                                          "BANCO GENERAL RUMINAHUI" = "BANCO GENERAL RUMIÑAHUI",
                                          "CACECH"="CACEZCH" ,
                                          "COOP. COOPROGRESO" ="COOPROGRESO")

## buscar casos por separado para analizarlos, posibles errores
a <- unique(competencia.atm[,c("Provincia","Ciudad")]) %>% as.data.frame() # al no ser muchos casos se puede revisar a mano
a

# Depuracion Base 1 // caracteres  --------------------------------------------------
competencia.atm <- 
  competencia.atm %>% 
  mutate(year = as.numeric(year(MES)), 
         mes = as.numeric(month(MES)),
         ID.selecion = seq(1:dim(competencia.atm)[1])) %>% # identificador global 
  arrange(year,mes) %>% 
  # expresiones regulares
  ## limpieza de puntos 
  mutate(Latitud = gsub(",","\\.", Latitud), #--> ojo a la hora de denotar puntos 
         Longitud = gsub(",","\\.", Longitud),
         
         Latitud = (gsub("\\s","", Latitud)),
         Longitud = (gsub("\\s","", Longitud)),
         
         Ubicación = str_to_upper(Ubicación), #--> palabras en mayusculas
         Ubicación = chartr("ÁÉÍÓÚ","AEIOU", Ubicación), #--> extraccion de tildes
         Ubicación = as.factor(gsub("\\s","", Ubicación)), #---> extraccion de espacios
         
         Región = str_to_upper(Región),
         Región = chartr("ÁÉÍÓÚ","AEIOU", Región),
         
         Provincia = str_to_upper(Provincia),
         Provincia = chartr("ÁÉÍÓÚ","AEIOU", Provincia),
         
         Ciudad = str_to_upper(Ciudad),
         Ciudad = chartr("ÁÉÍÓÚ","AEIOU", Ciudad),
         
         
         Institución = str_to_upper(Institución),
         Institución = chartr("ÁÉÍÓÚ","AEIOU", Institución),
         
         Dirección = str_to_upper(Dirección),
         Dirección = chartr("ÁÉÍÓÚ","AEIOU", Dirección),
         Dirección = gsub("\\-|\\.","",Dirección), #--> eliminacion de signos
         
         `Nombre de identificación de ATM` = 
           str_to_upper(`Nombre de identificación de ATM`),
         `Nombre de identificación de ATM` = 
           chartr("ÁÉÍÓÚ","AEIOU", `Nombre de identificación de ATM`),
         `Nombre de identificación de ATM`  = 
           gsub("\\-|\\.|\\FF|\\MM|\\MF", #--> eliminacion de signos
                "",`Nombre de identificación de ATM` ),
         
         
         # generacion de alguna clave para tratamiento --> NOMBRE CON EL QUE SE TRABAJARA
         ID.TEMPORAL = paste(Institución,
                             `Nombre de identificación de ATM`),
         
         # mejoras para provincias
         Provincia.1 = 
           case_when(Provincia == "GUAYAS" & 
                       Ciudad == "SANTA ELENA" ~ "SANTA ELENA",
                     
                     Provincia == "IMBABURA"&
                       Ciudad == "CAYAMBE" ~ "PICHINCHA",
                     
                     Provincia == "IMBABURA"&
                       Ciudad == "CAYAMBE" ~ "PICHINCHA",
                     
                     Provincia == "CHIMBORAZO"&
                       Ciudad == "SAN PEDRO DE PELILEO" ~ "TUNGURAHUA",
                     
                     Provincia == "GUAYAS"&
                       Ciudad == "MANTA" ~ "MANABI",
                     
                     Provincia == "GUAYAS"&
                       Ciudad == "SALINAS" ~ "SANTA ELENA",
                     
                     Provincia == "SANTO DOMINGO DE LOS TSACHILAS"&
                       Ciudad == "LA CONCORDIA" ~ "EMESRALDAS")) %>% 
  filter(Provincia != "GALAPAGOS") # descartamos galapagos

# remplazar las provincias o ciudades corregidas
competencia.atm$Provincia <- as.character(competencia.atm$Provincia)  

competencia.atm[which(!is.na(competencia.atm$Provincia.1)),
                c("Provincia")] <- 
                      competencia.atm[which(!is.na(competencia.atm$Provincia.1)),
                                      c("Provincia.1")]

competencia.atm$Provincia <- as.factor(competencia.atm$Provincia)  
competencia.atm <- competencia.atm %>% select(-Provincia.1)

# Limpieza de lat y long ------------------------------------------------------------
# limpieza con depuraciond de coordenadas, visto en el anterior codigo
competencia.atm <- competencia.atm %>% mutate(Lat.new = Latitud,
                                              lon.new = Longitud)

competencia.atm <- competencia.atm %>% mutate(lon.new.1 = gsub("\\.","", lon.new),
                                                lon.new.1 = gsub("-","", lon.new.1),
                                                lon.lenh = str_length(lon.new.1),
                                                lon.new.2 = str_sub(lon.new.1,1,2),
                                                lon.new.3 = str_sub(lon.new.1,3,lon.lenh),
                                                lon.new = paste0(lon.new.2,".",lon.new.3)) %>% 
                                        select(-lon.new.1,-lon.lenh,-lon.new.2, -lon.new.3)

competencia.atm <- competencia.atm %>% mutate(lon.new = paste0("-", lon.new),
                                              lon.new = as.numeric(lon.new),
                                              Lat.new = as.numeric(Lat.new)) 


# Segmentacion de data --------------------------------------------------------------
# separamos los datos 
dim(competencia.atm) #--> total data
## data con geo 
data.evolucion <- competencia.atm %>% filter(!is.na(Lat.new),!is.na(lon.new))
dim(data.evolucion) #---> data con datos geo
### data sin geo 
data.corregir.geo <- competencia.atm %>% filter(is.na(Lat.new)|is.na(lon.new))
dim(data.corregir.geo)  #---> data sin datos geo

# Correccion de lat y long ----------------------------------------------------------
setwd(wd2)
mapa <- read_sf("nxprovincias.shp")
mapa <- mapa %>% filter(DPA_DESPRO != "GALAPAGOS")
mapa <- st_transform(mapa, "+init=epsg:4326")

ggplot(mapa) +
  geom_sf()

## puntos
atm <- data.frame(y = data.evolucion$Lat.new, x = data.evolucion$lon.new)
atm <- st_as_sf(atm, coords = c("x", "y"), crs = st_crs(mapa))

atm$ID.temp <- seq(1,dim(atm)[1])

## base de puntos
data.evolucion <- data.evolucion %>% mutate(ID.temp = seq(1,dim(atm)[1]))
provincias.puntos <- unique(data.evolucion$Provincia)                          

correctos <- c() ## se guarda la id de georreff correctamente en provincia

for(i in 1:length(provincias.puntos)){
  cat(i)
  base.provincia <- data.evolucion %>% filter(Provincia == provincias.puntos[i], 
                                              Lat.new >= -5.016157, Lat.new <= 1.681835,
                                              lon.new >= -81.08368, lon.new <= -75.18715)
  poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[i])
  
  puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
  
  aux.dentro.poligono <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
  dentro.polig <- puntos.evaluar[aux.dentro.poligono,]
  correctos <- c(correctos,dentro.polig$ID.temp)
}


### data correcta a primera instancia ---> SON AQUELLOS QUE SI PERTENECEN A DONDE DICEN
# --> base general con correctos
geo.correctos <- 
  data.evolucion %>% 
  filter(ID.temp %in% c(correctos)) #---> vector de correctos
summary(geo.correctos$Lat.new)
summary(geo.correctos$lon.new)

print(paste0("observaciones correctas: ", as.character(dim(geo.correctos)[1])))
print(paste0("porcentaje: ", as.character((dim(geo.correctos)[1]/dim(data.evolucion)[1])*100)) )

## graficamos data
ggplot(mapa) + 
  geom_sf() + 
  geom_sf(data = atm %>% 
            filter(ID.temp %in% c(correctos)))

## promedio o triangulacion de puntos
# AL TENER UN CAJERO VARIOS PUNTOS DONDE SE UBICAN SE TOMA EL PROMEDIO PARA ASI TRIANGULAR LA POSICION
(Ejemplo_problema_bancos <- geo.correctos %>% 
  group_by(ID.TEMPORAL, Provincia) %>% 
  summarise(total = n()))

# ejemplo ---> BANCO DEL PACIFICO MANTA SHOPPING 1 ## existen similares nombres en cada provincia para cajeros

(ejemplo <- 
  geo.correctos %>% 
    filter(ID.TEMPORAL == "BANCO DEL PACIFICO MANTA SHOPPING 1" & Provincia == "MANABI") %>% 
    as.data.frame() %>% 
    select(Provincia, 
           `Nombre de identificación de ATM`, 
           Lat.new, lon.new))

plot(ejemplo$lon.new,ejemplo$Lat.new)

# trabajo sobre correctos
UNICO.GEO.CORRECTO <- 
  geo.correctos %>% group_by(ID.TEMPORAL, Provincia) %>% 
  summarise(Lat.new = mean(Lat.new),
            lon.new = mean(lon.new)) %>% 
  # ID para encontrar algunos cajeros no correctos que sean similares a los correctos
  # arreglar en ubiacion promedio y caracteristicas generales como:
  # provincias, latitud y longitud
  mutate(Id.union.corregir = 
           paste0(Provincia,ID.TEMPORAL)) # codigo que hace unico a un cajero

# mejorar
## RANQUEAR EL PROMEDIO Y GENERARMOS UNA CARACTERISTICA A MAYOR PROMEDIO MENOR SERA LA CALIDAD
## A MENOR PROMEDIO LAS DISTANCIAS BAJAS SERAN MAS PROBABLE QUE ESTEN CORRECTAS
# PODEMOS UTILIZAR LA VARIANZA PARA VER SI ESTAN CORRECTAS


# Corregir a los que estan afectados ------------------------------------------------
# se filtra los que aun siguen afectados en la ubicacion
# no sirven las coordenadas por lo que necesitan ser corregidas

#--->>> la primera solucion: es utilizar los datos correctos para arreglar los incorrectos
geo.corregir <- data.evolucion %>% 
  filter(!(ID.temp %in% 
             c(correctos))) %>% # utilizo el vector de correctos 
  mutate(Id.union.corregir = paste0(Provincia,ID.TEMPORAL))


print(paste0("observaciones por corregir: ", as.character(dim(geo.corregir)[1])))
print(paste0("porcentaje: ", as.character((dim(geo.corregir)[1]/dim(data.evolucion)[1])*100)) )
view(geo.corregir)

#--->>> se une los datos correctos -- a los que tienen un nombre similar pero distintos codigos
geo.corregir <- left_join(geo.corregir,
                          # extraigo los datos correctos para enriquecer los incorrectos
                          unique(UNICO.GEO.CORRECTO[,
                                                     c("ID.TEMPORAL","Lat.new","lon.new",
                                                       "Provincia","Id.union.corregir")]),
                          # utilizo los codigos que lo hacen unico
                          by = "Id.union.corregir")
view(geo.corregir)
# se elimina el codigo de empate
geo.corregir <- 
  geo.corregir %>% 
  select(-Id.union.corregir)

# se comienza a sustituir los datos donde existe empate, es decir estos cajeros tienen informacion funcional
# al tener varios datos en el tiempo, al menos uno deberia estar correcto, por lo cual se utiliza esta idea

# si existe datos empatados se remplaza los incorrectos con los correctos
geo.corregir[!is.na(geo.corregir$Lat.new.y),"Lat.new.x"] <- 
                                     geo.corregir[!is.na(geo.corregir$Lat.new.y),"Lat.new.y"]

geo.corregir[!is.na(geo.corregir$lon.new.y),"lon.new.x"] <- 
                                     geo.corregir[!is.na(geo.corregir$lon.new.y),"lon.new.y"]

geo.corregir[!is.na(geo.corregir$Provincia.y),"Provincia.x"] <- 
                                      geo.corregir[!is.na(geo.corregir$Provincia.y),"Provincia.y"]

# se elimina las columnas de enriquecimiento
geo.corregir <- geo.corregir %>% select(-Lat.new.y,-lon.new.y,-ID.TEMPORAL.y)

# se renombra las columnas para seguir trabajando con normalidad
names(geo.corregir)[4] <- "Provincia"
names(geo.corregir)[18] <- "Lat.new"
names(geo.corregir)[19] <- "lon.new"
names(geo.corregir)[17] <- "ID.TEMPORAL"


### probando la validez de los datos corregidos

lista.unir.geo.correctos <-
  geo.corregir %>% 
  filter(!is.na(Provincia.y)) # se toma los cajeros que si tienen datos corregidos
view(lista.unir.geo.correctos) ## cuatos datos son arreglados por enriquecimiento

# graficar los datos corregidos para revisar que esten correctos
a <- data.frame(y = lista.unir.geo.correctos$Lat.new, x = lista.unir.geo.correctos$lon.new)

a <- st_as_sf(a,coords = c("x","y"),crs=st_crs(mapa))

# se grafica como verificacion simple
ggplot(mapa) + 
  geom_sf() + 
  geom_sf(data=a)

mapa %>% 
ggplot() + 
  geom_sf() + 
  geom_sf(data=a)


# se agregan los datos
lista.unir.geo.correctos <- as.data.frame(lista.unir.geo.correctos %>%
                                              mutate(calidad.info = "medio.herencia")) %>%
                                              select(-Provincia.y)

### aumento los resultados a la base general de datos correctos
## la calidad de la informacion permite mapear cuales coordenadas son seguras para la toma de decisiones

geo.correctos <- rbind(as.data.frame(geo.correctos %>% mutate(calidad.info = "alta")),
                       as.data.frame(lista.unir.geo.correctos))

## exclusion de datos correctos dejando los incorrectos
geo.corregir <- geo.corregir %>% filter(is.na(Provincia.y))

# Segundo proceso de datos ----------------------------------------------------------
# matriz de rango de puntos, pemirte conocer en que areas en promedio se encuentran los puntos de interes
matriz.rangos.puntos <- 
  geo.correctos %>% 
  group_by(Provincia) %>% 
  filter(calidad.info == "alta") %>% 
  summarise(max(lon.new),min(lon.new),max(Lat.new),min(Lat.new))


# Verificacion de puntos dentro de poliginos 2 distancia 100 metros -----------------
## existen algunos valores dentro de polignos 2da revision
## puntos
atm.2 <- data.frame(y = geo.corregir$Lat.new, x = geo.corregir$lon.new)
atm.2 <- st_as_sf(atm.2,coords = c("x","y"),crs=st_crs(mapa))

## cantidad de privincias en el ecuador contador i
provincias.puntos <- unique(data.evolucion$Provincia)
atm.2$ID.temp <- geo.corregir$ID.temp

correctos2 <- c()

for(i in 1:length(provincias.puntos)){
  cat(i)
  base.provincia <- geo.corregir %>% filter(Provincia == provincias.puntos[i], 
                                            Lat.new >= -5.016157, Lat.new <= 1.681835,
                                            lon.new >= -81.08368, lon.new <= -75.18715)
  poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[i])

  puntos.evaluar <- atm.2 %>% filter(ID.temp %in% c(base.provincia$ID.temp))
  ## nuvea funcion: st_is_within_distance(puntos.evaluar, poligono.provincia, sparse = F, dist = 100)
  aux.dentro.polig <- st_is_within_distance(puntos.evaluar, poligono.provincia, sparse = F, dist = 100)
  
  dentro.polig <- puntos.evaluar[aux.dentro.polig,]
  correctos2 <- c(correctos2,dentro.polig$ID.temp)
}

geo.corregir.listos <- 
  geo.corregir %>% 
  filter(ID.temp %in% c(correctos2)) %>% 
  mutate(calidad.info = "media (distancia 100)") %>% 
  select(-Provincia.y)
geo.corregir <- geo.corregir %>% filter(!(ID.temp %in% c(correctos2)))
print(paste("se corrigen por tratamiento de distancias:", dim(geo.corregir.listos)[1]))

## nuevos correctos por distancia 
geo.correctos <- rbind(as.data.frame(geo.correctos), as.data.frame(geo.corregir.listos))

# Verificacion de puntos dentro de poliginos 2 distancia 150 metros -----------------
## existen algunos valores dentro de polignos 2da revision
## puntos
atm.2 <- data.frame(y = geo.corregir$Lat.new, x = geo.corregir$lon.new)
atm.2 <- st_as_sf(atm.2,coords = c("x","y"),crs=st_crs(mapa))

## cantidad de privincias en el ecuador contador i
provincias.puntos <- unique(data.evolucion$Provincia)
atm.2$ID.temp <- geo.corregir$ID.temp

correctos2 <- c()

for(i in 1:length(provincias.puntos))
{
  cat(i)
  base.provincia <- geo.corregir %>% filter(Provincia == provincias.puntos[i], 
                                            Lat.new >= -5.016157, Lat.new <= 1.681835,
                                            lon.new >= -81.08368, lon.new <= -75.18715)
  poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[i])
  
  puntos.evaluar <- atm.2 %>% filter(ID.temp %in% c(base.provincia$ID.temp))
  
  aux.dentro.polig <- st_is_within_distance(puntos.evaluar, poligono.provincia, sparse = F, dist = 150)
  dentro.polig <- puntos.evaluar[aux.dentro.polig,]
  correctos2 <- c(correctos2,dentro.polig$ID.temp)
}

geo.corregir.listos <- geo.corregir %>% filter(ID.temp %in% c(correctos2)) %>% 
  mutate(calidad.info = "media (distancia 150)") %>% 
  select(-Provincia.y)

print(paste("se corrigen por tratamiento de distancias:", dim(geo.corregir.listos)[1]))

geo.corregir <- geo.corregir %>% filter(!(ID.temp %in% c(correctos2)))


## nuevos correctos por distancia 
geo.correctos <- rbind(as.data.frame(geo.correctos), as.data.frame(geo.corregir.listos))

# Verificacion de puntos dentro de poliginos 2 distancia 200 metros -----------------
## existen algunos valores dentro de polignos 2da revision
## puntos
atm.2 <- data.frame(y = geo.corregir$Lat.new, x = geo.corregir$lon.new)
atm.2 <- st_as_sf(atm.2,coords = c("x","y"),crs=st_crs(mapa))

## cantidad de privincias en el ecuador contador i
provincias.puntos <- unique(data.evolucion$Provincia)
atm.2$ID.temp <- geo.corregir$ID.temp

correctos2 <- c()

for(i in 1:length(provincias.puntos)){
  cat(i)
  base.provincia <- geo.corregir %>% filter(Provincia == provincias.puntos[i], 
                                            Lat.new >= -5.016157, Lat.new <= 1.681835,
                                            lon.new >= -81.08368, lon.new <= -75.18715)
  poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[i])
  
  puntos.evaluar <- atm.2 %>% filter(ID.temp %in% c(base.provincia$ID.temp))
  
  aux.dentro.polig <- st_is_within_distance(puntos.evaluar, poligono.provincia, sparse = F, dist = 200)
  dentro.polig <- puntos.evaluar[aux.dentro.polig,]
  correctos2 <- c(correctos2,dentro.polig$ID.temp)
}

geo.corregir.listos <- 
  geo.corregir %>% 
  filter(ID.temp %in% c(correctos2)) %>% 
  mutate(calidad.info = "media (distancia 200)") %>% 
  select(-Provincia.y)

print(paste("se corrigen por tratamiento de distancias:", dim(geo.corregir.listos)[1]))

geo.corregir <- geo.corregir %>% filter(!(ID.temp %in% c(correctos2)))

## nuevos correctos por distancia 
geo.correctos <- rbind(as.data.frame(geo.correctos), as.data.frame(geo.corregir.listos))


# Arreglo final  --------------------------------------------------------------------
geo.corregir.1 <- geo.corregir %>% mutate(limpia.lat = 
                                            gsub("\\.","",as.character(Lat.new)),
                                          limpia.lat = gsub("-","",limpia.lat),
                                          limpia.lat = as.numeric(limpia.lat))

correctos3 <- c()

for(i in 1:10)
{
  cat(i)
  if(i== 1)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0(lat.1, ".", lat.2))
 
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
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
    
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1b <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  cat(i)
  if(i== 3)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0("0.0",lat.1, lat.2))
    
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1c <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  cat(i)
  if(i== 4)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0("0.00",lat.1, lat.2))
    
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1d <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  cat(i)
  if(i== 5)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0("0.000",lat.1, lat.2))
    
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1e <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  cat(i)
  if(i== 6)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0("-",lat.1, ".", lat.2))
    
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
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
                                                lat.final = paste0("-0.",lat.1, lat.2))
    
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1g <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  cat(i)
  if(i== 8)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0("-0.0",lat.1, lat.2))
    
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1h <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  cat(i)
  if(i== 9)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0("-0.00",lat.1, lat.2))
    
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1i <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
  cat(i)
  if(i== 10)
  {
    geo.corregir.1 <- geo.corregir.1 %>% mutate(lat.1 = str_sub(limpia.lat,1,1),
                                                lat.leng = str_length(limpia.lat),
                                                lat.2 = str_sub(limpia.lat,2,lat.leng),
                                                lat.final = paste0("-0.000",lat.1, lat.2))
    
    atm <- data.frame(y = as.numeric(geo.corregir.1$lat.final),x=geo.corregir.1$lon.new)   
    atm <- st_as_sf(atm,coords=c("x","y"),crs=st_crs(mapa))  
    atm$ID.temp <- geo.corregir.1$ID.temp
    
    ## base puntos
    provincias.puntos <- unique(data.evolucion$Provincia)
    
    for(j in 1:length(provincias.puntos))
    {
      cat(j)
      base.provincia <- geo.corregir.1 %>% filter(Provincia == provincias.puntos[j])
      poligono.provincia <- mapa %>% filter(DPA_DESPRO == provincias.puntos[j])
      
      puntos.evaluar <- atm %>% filter(ID.temp %in% c(base.provincia$ID.temp))
      
      aux.dentro.polig <- st_intersects(puntos.evaluar, poligono.provincia, sparse = F)
      dentro.polig <- puntos.evaluar[aux.dentro.polig,]
      correctos3 <- c(correctos3, dentro.polig$ID.temp)
    }
    
    geo.corregir.1k <- geo.corregir.1 %>% filter(ID.temp %in% c(correctos3))
    
    geo.corregir.1 <- geo.corregir.1 %>% filter(!(ID.temp %in% c(correctos3)))
  }
  
}


# Comprobacion de cruces entre resultados no existen duplicados ---------------------
### revisar que siempre salga null 


if(dim(rbind(geo.corregir.1a %>% filter(ID.temp %in% c(geo.corregir.1b$ID.temp)),
             geo.corregir.1a %>% filter(ID.temp %in% c(geo.corregir.1c$ID.temp)),
             geo.corregir.1a %>% filter(ID.temp %in% c(geo.corregir.1f$ID.temp)),
             geo.corregir.1a %>% filter(ID.temp %in% c(geo.corregir.1g$ID.temp)),
             
             geo.corregir.1b %>% filter(ID.temp %in% c(geo.corregir.1c$ID.temp)),
             geo.corregir.1b %>% filter(ID.temp %in% c(geo.corregir.1f$ID.temp)),
             geo.corregir.1b %>% filter(ID.temp %in% c(geo.corregir.1g$ID.temp)),

             geo.corregir.1c %>% filter(ID.temp %in% c(geo.corregir.1f$ID.temp)),
             geo.corregir.1c %>% filter(ID.temp %in% c(geo.corregir.1g$ID.temp)),
             
             geo.corregir.1f %>% filter(ID.temp %in% c(geo.corregir.1g$ID.temp))))[1]==0)
{print("NOTA: no se debe revisar problemas")}else{print("PELIGRO : existen cruces de valores// revisar")}

# Union de resultados ultima correccion  --------------------------------------------

listo.corrcion.casos.posibles <- rbind(as.data.frame(geo.corregir.1a,geo.corregir.1b,
                                                     geo.corregir.1c,geo.corregir.1d,
                                                     geo.corregir.1e,geo.corregir.1f,
                                                     geo.corregir.1g,geo.corregir.1h,
                                                     geo.corregir.1i,geo.corregir.1k)) 

listo.corrcion.casos.posibles$Lat.new <- listo.corrcion.casos.posibles$lat.final
listo.corrcion.casos.posibles <- listo.corrcion.casos.posibles %>% 
                                                    mutate(calidad.info = "bajo.menos.manual") %>% 
                                                    select(-Provincia.y,-limpia.lat,
                                                           -lat.1, -lat.leng, -lat.2, -lat.final)
### NUEVA LIMPIEZA DE CORREGIR 
geo.corregir <- geo.corregir %>% filter(!(ID.temp %in% c(listo.corrcion.casos.posibles$ID.temp)))
dim(geo.corregir)

# Nueva base correcta ---------------------------------------------------------------

geo.correctos <- rbind(geo.correctos,listo.corrcion.casos.posibles)
dim(geo.correctos)
print(paste0("observaciones correctas: ", as.character(dim(geo.correctos)[1])))
print(paste0("porcentaje: ", as.character((dim(geo.correctos)[1]/dim(data.evolucion)[1])*100)) )


print(paste0("observaciones por corregir: ", as.character(dim(geo.corregir)[1])))
print(paste0("porcentaje: ", as.character((dim(geo.corregir)[1]/dim(data.evolucion)[1])*100)) )


-# Final correcion  ------------------------------------------------------------------
## reviso si los datos correctos coinciden con al menos uno que tenga coordenadas

# genero clave de datos con coordenada
geo.correctos <- geo.correctos %>% mutate(id.completa = paste0(ID.TEMPORAL,Provincia))

#genero clave con datos sin coordenada
data.corregir.geo <- data.corregir.geo %>% mutate(id.completa = paste0(ID.TEMPORAL,Provincia))

# compruebo la existencia de datos que tengan la misma ID
data.corregir.geo %>% 
  filter(id.completa %in% c(geo.correctos$id.completa))
# por el momento no existen por lo que no se ejecuta

# al no encontrar ninguna similaridad el codigo no afecta a ningun tipo de cajero
a1 <- geo.correctos[!duplicated(geo.correctos[,"id.completa"]),
                    c("Institución","Provincia","lon.new","Lat.new","id.completa")]

data.corregir.geo <- left_join(data.corregir.geo,a1,"id.completa")

listo.geo.union.sin.lot.lat <- data.corregir.geo %>% filter(!is.na(Provincia.y))
listo.geo.union.sin.lot.lat$Lat.new.x <- listo.geo.union.sin.lot.lat$Lat.new.y
listo.geo.union.sin.lot.lat$lon.new.x <- listo.geo.union.sin.lot.lat$lon.new.y

listo.geo.union.sin.lot.lat <- listo.geo.union.sin.lot.lat %>%
                                  select(-Institución.y, -Provincia.y,-lon.new.y,-Lat.new.y,
                                         -id.completa)

names(listo.geo.union.sin.lot.lat)[2] <- "Institución"
names(listo.geo.union.sin.lot.lat)[4] <- "Provincia"
names(listo.geo.union.sin.lot.lat)[19] <- "lon.new"
names(listo.geo.union.sin.lot.lat)[18] <- "Lat.new"

geo.correctos <- geo.correctos %>% select(-id.completa)

listo.geo.union.sin.lot.lat$ID.temp <- NA
listo.geo.union.sin.lot.lat$calidad.info <- "medio.bajo.union.no.lat.lon"



# Correcion union no analizados -----------------------------------------------------
geo.correctos <- rbind(as.data.frame(geo.correctos), as.data.frame(listo.geo.union.sin.lot.lat))

## dar formato general
## excluir los datos corregidos de la data de correccion general
data.corregir.geo <- data.corregir.geo %>% filter(is.na(Provincia.y))
# limpio columnas generales
data.corregir.geo <- data.corregir.geo %>% select(-Institución.y,-lon.new.y,-Provincia.y,-Lat.new.y)

data.corregir.geo$ID.TEMPORAL <- NA
data.corregir.geo$ID.temp <- NA
data.corregir.geo$calidad.info <- "No.corregida.sin.geo"


data.corregir.geo$id.completa <- NULL
names(data.corregir.geo)[2] <- "Institución"
names(data.corregir.geo)[4] <- "Provincia"
names(data.corregir.geo)[19] <- "lon.new"
names(data.corregir.geo)[18] <- "Lat.new"

geo.corregir$id.Latlon <- NULL
geo.corregir$Provincia.y  <- NULL
geo.corregir$calidad.info <- "No.corregida"

geo.corregir <- rbind(as.data.frame(geo.corregir), as.data.frame(data.corregir.geo))

base.final <- rbind(geo.correctos,geo.corregir)



# Georreff no data NA en coordenadas ------------------------------------------------

centros <- as.data.frame(st_centroid(mapa[,c("DPA_DESPRO","geometry")]))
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

# se une los cajeros con los puntos centros de las provincias 
# --> para ser mas preciso, se puede tomar el promedio de los puntos de un banco

base.final <- left_join(base.final,centros[,c(1,5,6)], by="Provincia")

## se toma los vacios donde no se tiene coordenadas lat y long
base.final[is.na(base.final$Lat.new.x),"Lat.new.x"] <- 
                                            base.final[is.na(base.final$Lat.new.x),"Lat.new.y"]

base.final[is.na(base.final$lon.new.x),"lon.new.x"] <- 
                                              base.final[is.na(base.final$lon.new.x),"lon.new.y"]

base.final$lon.new.y <- NULL
base.final$Lat.new.y <- NULL
names(base.final)[18] <- "Lat new"
names(base.final)[19] <- "lon new"

setwd(wd1)
rio::export(base.final,"capa_competencia_1.csv")
