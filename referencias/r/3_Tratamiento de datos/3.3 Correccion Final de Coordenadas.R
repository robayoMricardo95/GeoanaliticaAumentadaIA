# remove(list = ls(all.names = T))

install.packages("SnowballC")
install.packages("data.table")

library(lubridate)
library(SnowballC)
library(tidytext)
library(tidyverse)
library(tm)
library(widyr)
library(stringdist)
library(sf)

# 0. Correccion de coordenadas erroneas ------------------------------------------------
wd1 = "C:/Users/rrobayo/Documents/Varios/See/CursoDatosEspaciales_16oct2023/5. Material/Data Points"
setwd(wd1)
dir()

CapaCampetencia <- data.table::fread( "capa_competencia_1.csv",encoding = "UTF-8")

CapaCampetencia <-
  CapaCampetencia %>% 
  mutate(Latitud = `Lat new`, Longitud=`lon new`) %>% 
  select(-`Lat new`,-`lon new`) %>% 
  rename(Banco = Institución)

summary(CapaCampetencia$Latitud)
summary(CapaCampetencia$Longitud)
#  extracion de provincias de competencia
ProvinciasCompetencia <- unique(CapaCampetencia$Provincia)
ProvinciasCompetencia

### 0.1 shp subcircuitos
setwd("C:\\Users\\rrobayo\\Documents\\Varios\\See\\CursoDatosEspaciales_16oct2023\\5. Material\\Shape File\\Semplades")
dir()

Subcircuitos <- sf::read_sf("SUBCIRCUITOS.shp")
Subcircuitos <- sf::st_transform(Subcircuitos, "+init=epsg:4326")

# extraigo columnas de interes
names(Subcircuitos) # ranking de la PN para subcircuitos
table(Subcircuitos$RANKING_DG)

Subcircuitos$PROVINCIA <- as.factor(Subcircuitos$PROVINCIA)
unique(Subcircuitos$PROVINCIA)


# 1. Codigo de verificacion de subc ----------------------------------------------------
# se busca encontrar a que poligono de subcircuito pertenecen los cajeros
# cuando no exista al menos mas de uno con el nombre similar es posible que no pertenezca a ese poligono

AtmFinal <- data.frame()
## base de puntos
for(i in 1:length(ProvinciasCompetencia)){
  
  cat(i)
  # se utiliza puntos por provincia para reducir la exigencia computacional
  amts <- CapaCampetencia %>% 
    filter(Provincia==ProvinciasCompetencia[i], 
           Latitud >= -5.016157, Latitud <= 1.681835,
           Longitud >= -81.08368, Longitud <= -75.18715) %>% 
    select(Latitud,Longitud,ID.selecion,Provincia)
  
  ## construccion de base para filtrado 
  amts1 <- amts %>% 
    mutate(ID=seq(1,nrow(amts))) %>% 
    as.data.frame()
  
  #### transformacion a espacial
  amts <- data.frame(y = as.numeric(amts$Latitud), 
                     x = as.numeric(amts$Longitud))
  
  amts <- st_as_sf(amts, coords = c("x", "y"), 
                   crs = st_crs(Subcircuitos))
  
  amts <- amts %>% 
    mutate(ID = seq(1:nrow(amts)))  
  
  #### valores de subcircuitos
  SubcircuitosPruebaIncio <- Subcircuitos %>% 
    filter(PROVINCIA==unique(amts1$Provincia))
  
  for(j in 1:nrow(SubcircuitosPruebaIncio)){
    
    SubcircuitosPrueba <- SubcircuitosPruebaIncio[j,]
    
    aux.dentro.poligono <- st_intersects(amts, SubcircuitosPrueba, sparse = F)
    amtsbase <- amts1[aux.dentro.poligono,]
    
    if(nrow(amtsbase)>0) 
    {
      amtsbase <- amtsbase %>% mutate(CodSubcircuitos=(SubcircuitosPrueba$COD_SUBCIR),
                                      Subcircuitos=(SubcircuitosPrueba$CIRCUITO)) 
      
      AtmFinal <- rbind(AtmFinal,as.data.frame(amtsbase))
    }
    
  }
} 

names(AtmFinal)[1] <-  "Latitud1"
names(AtmFinal)[2] <-  "Longitud1"
summary(AtmFinal['Latitud1'])
summary(AtmFinal['Longitud1'])

CapaCampetencia <- left_join(CapaCampetencia,AtmFinal,by="ID.selecion")


# 2. Tratamiento de texto --------------------------------------------------------------
# Limpieza 1 ------------------------------------------------------------------------
#*** Carga de stopwords ----------------------------------------------------------------
wd2 = "C:\\Users\\rrobayo\\Documents\\Varios\\See\\CursoDatosEspaciales_16oct2023\\5. Material\\StopWords"
setwd(wd2)
stopwords_es_1 = readxl:: read_excel("CustomStopWords.xlsx")
stopwords_es_2 = tibble(Palabra=tm::stopwords(kind = "es"), Fuente="tm")
## incluye numeros puede afectar en este caso las dirrecciones
# stopwords_es_3 = tibble(Palabra=stopwords::stopwords(language = "es", source = "stopwords-iso")
#                         , Fuente="stopwords-iso")
stopwords_es_4 = tibble(Palabra=stopwords::stopwords(language = "es", source = "snowball")
                        , Fuente="snowball")

stopwords_es = rbind(stopwords_es_1,
                     stopwords_es_2,
                     #stopwords_es_3,
                     stopwords_es_4)

stopwords_es = stopwords_es[!duplicated(stopwords_es$Palabra),]
numeros <- as.character(c(0,1:9))
stopwords_es <- stopwords_es %>% filter(!(Palabra %in% c(numeros)))

remove(stopwords_es_1, 
       stopwords_es_2, 
       #stopwords_es_3, 
       stopwords_es_4)
names(stopwords_es)[1] <- "word"

incluir <- c("usd","hipotecaria","ubicado","ubicada","sector","parr","hipoteca","m2", "parroquia",
             "infraestructura", "terreno","casa","mts","mz")
fuente <- "propia"
mas.stopwords <- data.frame(word = incluir, Fuente = fuente)
stopwords_es <- rbind(stopwords_es,mas.stopwords)

#### analisis 1
CapaCampetencia$DireccionPunto <- chartr("ÁÉÍÓÚ", "AEIOU",str_to_upper(CapaCampetencia$Dirección))
CapaCampetencia$DireccionPunto <- chartr("ÀÈÌÒÙ", "AEIOU",str_to_upper(CapaCampetencia$Dirección))

similaridad.valor.originalFinal <- data.frame()
similaridad.valor.original <- data.frame()
Provincias <- unique(CapaCampetencia$Provincia.x)

for(w in 1){
  
  w=1
  
  DireccionesComparacion <- CapaCampetencia %>% 
    filter(Provincia.x == Provincias[w])
  
  ### obtenemos los cajeros unicos que van ha ser evaluados
  DireccionesComparacion <- unique(
    DireccionesComparacion[,c("CodSubcircuitos","Subcircuitos",
                              "Latitud","Longitud","Banco",
                              "DireccionPunto")])
  
  ## genero columna auxiliar de respaldo
  DireccionesComparacion$DireccionPuntoComp <- DireccionesComparacion$DireccionPunto
  
  ### inicializacion de variables
  c <- c() # valor de similaridad
  e <- c() # posicion de comparacion 
  m1 <- c() # direccion 1 
  m <- c() # direccion 2 
  k1 = 2 # valor inicial para for comparativo
  j=0 # valor inicial de contador 
  cod <- c() # subcircuito
  caract <- c() # 
  palabras <- c()
  lat1 <- c() ## latitud 1
  lat2 <- c() ## latitud 2
  long1 <- c() ## longitud 1
  long2 <- c() ## longitud 2
  similaridad.valor.original <- data.frame()
  
  ## ejemplo
  i=122
  lugaresSubcir <- unique(DireccionesComparacion$CodSubcircuitos)
  lugaresSubcir <- lugaresSubcir[!is.na(lugaresSubcir)]
  
  
  for(i in 1:length(lugaresSubcir)){ 
    
    i = 122
    cat(i)
    DireccionesComparacionAnalisis <- DireccionesComparacion %>% 
      filter(CodSubcircuitos==lugaresSubcir[i])
    
    ## existe informacion asociada a cada poligono
    ## existen mas de una direccion que pueden ser comparadas
    if(nrow(DireccionesComparacionAnalisis)>1){ 
      
      ## contador que avanza hasta el penultimo elemento comparativo
      for(j in 2:nrow(DireccionesComparacionAnalisis)-1){
        j=1
        dir1 <- DireccionesComparacionAnalisis[j,"DireccionPunto"] 
        
        for(k in 2:nrow(DireccionesComparacionAnalisis)){
          k = 2
          dir2 <- DireccionesComparacionAnalisis[k,"DireccionPuntoComp"]
          
          if(dir1!="" & dir2!="" &  dir1 != dir2){
            ### analisis se similaridad 
            similaridad1 <- gsub(",|\\.|mts","",dir1)
            similaridad2 <- gsub(",|\\.|mts","",dir2)
            
            similaridad <- data.frame(Direcciones.base = c(similaridad1,similaridad2),
                                      Direcciones = c(similaridad1,similaridad2))
            
            similaridad$Direcciones.base <- as.character(similaridad$Direcciones.base)
            similaridad$Direcciones <- as.character(similaridad$Direcciones)
            
            similaridad <- similaridad %>% 
              unnest_tokens(word,Direcciones) %>%
              ### primeros resultados son buenos
              anti_join(stopwords_es) %>% 
              mutate(numeros = as.numeric(word), 
                     filtro = case_when(numeros >= 1000 ~ 1,
                                        T ~ 0)) %>% 
              filter(filtro!=1) %>% 
              select(-numeros,-filtro) %>% 
              count(Direcciones.base,word)
            
            similaridadAuxiliar <- similaridad %>% 
              group_by(word) %>%
              summarise(TotalPalabrasFiltro = sum(n))
            
            dist.id.final.1 <- similaridad %>% 
              pairwise_similarity(Direcciones.base,
                                  word,
                                  n, 
                                  upper =F)
            
            ## al menos algunas palabras similares
            if(max(similaridadAuxiliar$TotalPalabrasFiltro)>=2){
              
              if(length(dist.id.final.1$similarity)>0){
                
                ### almacenar similaridad
                c <- c(c,dist.id.final.1$similarity)
                # posicion de comparacion 
                e <- c(e,i)
                # direccion 1 
                m <- c(m,similaridad1)
                # direccion 2 
                m1 <- c(m1,similaridad2)
                cod <- c(cod,lugaresSubcir[i])
                ### dir 1
                lat1 <- c(lat1,DireccionesComparacionAnalisis$Latitud[j]) 
                long1 <- c(long1,DireccionesComparacionAnalisis$Longitud[j] )
                ### dir 2
                lat2 <- c(lat2,DireccionesComparacionAnalisis$Latitud[k] )
                long2 <- c(long2,DireccionesComparacionAnalisis$Longitud[k]) 
                
              }
              
            }
          }
        }
        
      }
    }
  }
  
  similaridad.valor.original <- data.frame(
    valor = c, 
    posicion = e,
    dir1=m,dir2=m1, 
    subcr=cod,
    lat1=lat1,
    long1=long1,
    lat2=lat2,
    long2=long2)
  
  print(paste0("-------------",Provincias[w],"----------------------"))
  similaridad.valor.originalFinal <- rbind(similaridad.valor.originalFinal,similaridad.valor.original)
}


similaridad.valor.originalFinal <- 
  similaridad.valor.originalFinal %>% 
  mutate(DiffLat = abs(abs(lat1)-abs(lat2)),
         DiffLong = abs(abs(long1)-abs(long2)))

lugaresSubcir <- unique(similaridad.valor.originalFinal$subcr)

BaseDir1 <- data.frame()
BaseDir2 <- data.frame()

for(i in 1:length(lugaresSubcir))
{
  
  i = 1 
  cat(i)
  Base_Analizar <- similaridad.valor.originalFinal %>% 
    filter(subcr==lugaresSubcir[i])
  
  if(nrow(Base_Analizar)>0){
    
    ### analisis de valores de similaridad generales
    Base_Analizar$SituacionFinalCoor <- NA
    Base_Analizar[which(Base_Analizar$valor>=0.50),"SituacionFinalCoor"] <- "Aprueba"
    
    Base_Analizar[which(Base_Analizar$valor>=0.40 &
                          Base_Analizar$valor<0.50),"SituacionFinalCoor"] <- "Semi Aprueba"
    
    Base_Analizar[which(Base_Analizar$valor>=0.30 &
                          Base_Analizar$valor<0.40),"SituacionFinalCoor"] <- "Revisar"
    
    Base_Analizar[which(Base_Analizar$valor<0.30,
                        Base_Analizar$valor>=0.20),"SituacionFinalCoor"] <- "Existe Problemas"
    
    Base_Analizar[which(Base_Analizar$valor<0.20),"SituacionFinalCoor"] <- "Problemas"
    
  }
}




