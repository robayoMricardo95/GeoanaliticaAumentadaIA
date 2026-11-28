
## Librerias 
# install.packages("plotly")
# install.packages("ggrepel")

library(tidyverse)
library(plotly)
library(sf)
library(ggrepel)
library(leaflet)
library(ggspatial)

repositorio_provincias <- "C:\\Users\\Usuario\\Desktop\\SEE\\Curso SEE 2da edicion material\\5. Material\\Shape File\\Provincias_Cantones_Parroquias"
setwd(repositorio_provincias)
dir()

### Desagregacion espacial usada por INEC
Provincias <- sf::read_sf("nxprovincias.shp") #--- esto 

# 5.0.1 tidyverse para datos espaciales (transpolable a todo tipo de datos) ---------
repositorio_datos <- "C:\\Users\\Usuario\\Desktop\\SEE\\Curso SEE 2da edicion material\\5. Material\\Data Points"
setwd(repositorio_datos) ### cargar información -----------------
dir()

# carga de data sin atributos espaciales
## ---> union de datos no espaciales con espaciales
load("Base_Delitos.RData") #-- esto
view(base_final_rural)
str(base_final_rural)
view(base_final_urbana)
provincias_antiguas_rural <- (base_final_rural$cod_provincias)
provincias_antiguas_urbano <- (base_final_urbana$PROVINCIAS)
length(provincias_antiguas_rural)
length(provincias_antiguas_urbano)

# 5.0.1.1 join de data --------------------------------------------------------------
## tener en cuanta la posibilidad de que existen varias columnas con el mismo nombre el join se hace
## si no se especifica con el by con todas las variables existentes

head(base_final_rural)
head(Provincias)

base_final_rural_DF <- left_join(
  base_final_rural %>% 
    rename(DPA_PROVIN = cod_provincias),
  Provincias,
  by = "DPA_PROVIN") # si no tiene by entiende la compatibilidad "DPA_PROVIN"

class(base_final_rural)
class(Provincias)
class(base_final_rural_DF)
length(base_final_rural_DF$PROVINCIAS)
base_final_rural_DF

# conserva sus propiedades de sfc  ---- esto >>>>
base_final_rural <- left_join(Provincias,
                              base_final_rural %>%
                                rename(DPA_PROVIN = cod_provincias))
class(base_final_rural)
provincias_cruce <- (base_final_rural$PROVINCIAS)
## revisar que tengamos las misma cantidad de provincias
length(provincias_cruce)
length(provincias_cruce) == length(provincias_antiguas_rural) ## no es igual
provincias_cruce ## tenemos NA que nos hacen falta 
provincias_antiguas_rural ## Provincias con informacion de delitos

### buscamos esos na
## indexacion: data.frame[c(filas), c(columnas)]
base_final_rural[ ,c("DPA_DESPRO","PROVINCIAS")] %>% 
  unique() %>% 
  st_drop_geometry() %>% 
  as.data.frame()

# otro metodo de hacer cruces --> corregir el anterior problema
# igual que sql entonces inner_join: solo toma los valores que existen en las dos tablas
base_final_urbana <- inner_join(
  Provincias,
  base_final_urbana %>% rename(DPA_PROVIN = cod_provincias), 
  by = "DPA_PROVIN") # tarea
class(base_final_urbana)

## caso para areas urbanas
base_final_urbana[,c("DPA_DESPRO","PROVINCIAS")] %>% 
  unique() %>% 
  st_drop_geometry() %>% 
  as.data.frame()

# practica en curso base_final_rural ---> en casa base_final_urbana
## Seccion de funciones, en si todas no afectan a la geometria y son aplicables a sfg o sfc 

# 5.0.1.2 subconjuntos de datos -----------------------------------------------------
# 5.0.1.2.1 indexacion --------------------------------------------------------------
# indexacion funciona y no altera la geometry de los sfc o sfg
# indexacion simple
base_final_rural_Guayas <- base_final_rural[9,]
base_final_rural_Guayas
class(base_final_rural_Guayas)
base_final_rural_Guayas %>% as.data.frame()
base_final_rural_Guayas %>% st_drop_geometry() %>% as.data.frame()

## seleccion de varias observaciones
base_final_rural_Varios <- base_final_rural[1:9,]
base_final_rural_Varios
base_final_rural_Varios %>% as.data.frame()
base_final_rural_Varios %>% st_drop_geometry() %>% as.data.frame()

## seleccion de filas y variables
base_final_rural_Varios <- base_final_rural[c(9,17,5),c(2,9,13:18)]
base_final_rural_Varios
base_final_rural_Varios %>% as.data.frame()
base_final_rural_Varios %>% st_drop_geometry() %>% as.data.frame()

## elminacion de variables  
base_final_rural_Varios <- base_final_rural[-c(9,17,5),c(2,9,13:18)]
base_final_rural_Varios
base_final_rural_Varios %>% as.data.frame()
base_final_rural_Varios %>% st_drop_geometry() %>% as.data.frame()

## extraccion de variables por medio de nombres
base_final_rural_Varios <- base_final_rural[-c(9,17,5),
                                            c("PROVINCIAS","FORTUITO","DivSolt")]
base_final_rural_Varios
base_final_rural_Varios %>% as.data.frame()
base_final_rural_Varios %>% st_drop_geometry() %>% as.data.frame()

## extraccion de provincias por medio de pruebas logicas
summary(base_final_rural)
(provincias_mayor_delitos <- base_final_rural$Are_km2 > 500)

base_final_rural_Varios <- base_final_rural[provincias_mayor_delitos, ]
base_final_rural_Varios
base_final_rural_Varios %>% as.data.frame()
base_final_rural_Varios %>% st_drop_geometry() %>% as.data.frame()

# extraemos mediante which que selecciona los lugares donde cumple las condiciones propuestas
buscando_prov_Na <- which(!(base_final_rural$DPA_PROVIN %in% provincias_antiguas_rural))
base_final_rural_Varios <- 
  base_final_rural[buscando_prov_Na,]

base_final_rural_Varios[,c("DPA_DESPRO","PROVINCIAS")] %>% 
  st_drop_geometry() %>% 
  as.data.frame()

# inverso
buscando_prov_sin_Na <- which(base_final_rural$DPA_PROVIN %in% provincias_antiguas_rural)
base_final_rural_Varios <- base_final_rural[buscando_prov_sin_Na,]

base_final_rural_Varios
base_final_rural_Varios[,c("DPA_DESPRO","PROVINCIAS")] %>% 
  unique() %>% 
  st_drop_geometry() %>% 
  as.data.frame()


# select, pull, slice, filter
# 5.0.1.2.2 select ------------------------------------------------------------------
# select 
base_final_rural_select <-  base_final_rural %>% 
  select(2,9,13:18) 
base_final_rural_select

# distintas formas de seleccionar con select de dplyr
(base_final_rural_select <-  base_final_rural %>% 
    #dplyr::select(2,9,13:18)
    dplyr::select(-"PROVINCIAS",-"HOMICIDIO",-"Desplazamiento 2")
  #dplyr::select(-c("PROVINCIAS","HOMICIDIO","Desplazamiento 2"))
)

# starts_with}
names(base_final_rural)
(base_final_rural_select <-
    base_final_rural %>% 
    dplyr::select(starts_with("prop"))) # solo las que comieznan con

# ends_with
(base_final_rural_select <-
    base_final_rural %>% 
    dplyr::select(ends_with(c("miento 2","miento 3","miento 5")))) # solo las palabras finales

# contains
(base_final_rural_select <-
    base_final_rural %>% 
    dplyr::select(contains(c("2","miento 3","o 5")))) # continene de cualquier tipo estas palabras


# 5.0.1.2.3 pull y sus ventajas -----------------------------------------------------
# extraer variables como vectores

# ingresar a elementos por medio de $
(provincias_normal <- base_final_rural$PROVINCIAS)

# pull  --> arroja un vector y no una tabla --> elmina la geometry
(provincias_pull <-
    base_final_rural %>% 
    #pull(7)
    pull("PROVINCIAS"))

# mantiene la geometry --> no son vectores
## indexacion
provincias_index_nombre <- base_final_rural[,"PROVINCIAS"] # mantine la geometry

## select
(provincias_select <-
    base_final_rural %>%
    select("PROVINCIAS"))

# filter  y sus limitaciones
(base_final_rural_filter <-
    base_final_rural %>% 
    filter(PROVINCIAS == provincias_normal[22]))

(base_final_rural_filter <-
    base_final_rural %>% 
    filter(PROVINCIAS == provincias_pull[1]))

## lanzan error al no ser vectores:provincias_index_nombre
(base_final_rural_filter <-
    base_final_rural %>% 
    filter(PROVINCIAS == provincias_index_nombre[1]))

provincias_index_nombre

### no funciona porque no es un vector:provincias_select
(base_final_rural_filter <-
    base_final_rural %>% 
    filter(PROVINCIAS == provincias_select[1]))
provincias_select

# 5.0.1.2.4 filter y sus aplicaciones -----------------------------------------------
## excluir las areas que no tenemos informacion para rural
# FILTRAR DE UNA FORMA SIMPLE Y DIRECTA

base_final_rural1 <- 
  base_final_rural %>% 
  filter(PROVINCIAS == DPA_DESPRO)

dim(base_final_rural1)

base_final_rural1[,c("DPA_DESPRO","PROVINCIAS")] %>% 
  unique() %>% 
  st_drop_geometry() %>% 
  as.data.frame()

# TOMAR LOS QUE TENIAMOS AL INCIO  ---> provincias_antiguas_rural
(base_final_rural2 <- 
    base_final_rural %>% 
    filter(DPA_PROVIN %in% provincias_antiguas_rural[c(1,5,12,6)]))

base_final_rural2[,c("DPA_DESPRO","PROVINCIAS")] %>% 
  unique() %>% 
  st_drop_geometry() %>% 
  as.data.frame()

# TOMAR LOS QUE NO TENEMOS PARA UBICARLOS
base_final_rural3 <- 
  base_final_rural %>% 
  filter(!(DPA_PROVIN %in% provincias_antiguas_rural[c(1,5,12,6)]))
as.data.frame(st_drop_geometry(unique(base_final_rural3[,c("DPA_DESPRO","PROVINCIAS")])))

# Filtrar por medio de criterios
(base_final_rural3 <- 
    base_final_rural %>% 
    filter(
      (Hurto > 100 | RoboLugares <= 50) # <= menor igual
      #& prop_pobreza >= 25 # mayor igual
      #& Are_km2 < 1000
    ))

# 5.0.1.2.5  slice ------------------------------------------------------------------
# slice
(base_final_rural_slice <-
   base_final_rural %>% 
   dplyr::slice(5:20))


# 5.0.1.2.6 todo junto --------------------------------------------------------------
# TOMAR LOS QUE NO TENEMOS PARA UBICARLOS
## seleciono las provincias que me interesan
provincias_antiguas_rural #

(base_final_rural3 <- 
    base_final_rural %>% 
    filter(DPA_PROVIN %in% provincias_antiguas_rural[c(1,17,9,14:21,2,8)], #| 
           gini_ingresos >= 0.1) %>% 
    select(starts_with(c("prop","gini","Prov")),
           contains("zamie")) %>%  # cambio de orden c("Prov","prop","gini")
    slice_max(prop_mujer_jefe,n = 5) %>% # nueva funcion
    arrange(desc(prop_mujer_jefe)) %>% ## funcion arrange ---> nueva
    st_drop_geometry() %>% 
    as.data.frame()
)

(base_final_rural3 <- 
    base_final_rural %>%     
    st_drop_geometry() %>% # si no necesitan la parte espacial pueden ya excluirla inicialmente
    filter(DPA_PROVIN %in% provincias_antiguas_rural[c(1,17,9,14:21,2,8)],
           gini_ingresos >= 0.1) %>% 
    select(starts_with(c("prop","gini","Prov")),
           contains("zamie")) %>%  # cambio de orden c("Prov","prop","gini")
    slice_min(prop_mujer_jefe,n = 5) %>% # nueva funcion
    arrange((prop_mujer_jefe)) %>% ## funcion arrange sin desc()
    slice(1:3) %>% 
    as.data.frame()
)



# 5.0.1.3 nuevas variables ----------------------------------------------------------
# 5.0.1.4 agregacion de datos -------------------------------------------------------

## renombrar las columnas
base_final_rural <- base_final_rural %>%  ## correr esto 
  rename(
    Delitos = Delitos.x, 
    Muertes = Muertes.x
  )
names(base_final_rural)
# ---> MuertesFortuitas

(base_final_rural_agregada_con_geom <- 
    base_final_rural %>% 
    mutate(Region = case_when(REN_CODIGO == "01" ~ "Sierra",
                              REN_CODIGO == "02" ~ "Costa",
                              REN_CODIGO == "03" ~ "Amazonia")) %>% 
    group_by(Region) %>%
    #summarise(MuertesProm = mean(Muertes), ......) %>% 
    summarise_all(list(mean)) %>% ##--> bondades de dplyr volvemnos a tener unificacion de poligonos
    #summarise_at()
    ungroup() %>% 
    filter(!is.na(Region)))

base_final_rural_agregada_con_geom[,c("PROVINCIAS","Region")] %>% 
  st_drop_geometry() %>% as.data.frame

### obtencion del promedio de valores del sfc
(base_final_rural_agregada_sin_geom <- 
    base_final_rural %>% 
    mutate(Region = case_when(REN_CODIGO == "01" ~ "Sierra",
                              REN_CODIGO == "02" ~ "Costa",
                              REN_CODIGO == "03" ~ "Amazonia")) %>% 
    group_by(Region) %>% 
    summarise_all(list(mean)) %>% 
    ungroup() %>% 
    filter(!is.na(Region)) %>%  
    st_drop_geometry())



# 5.2 graficas ----------------------------------------------------------------------
# Graficas simples ------------------------------------------------------------------
# grafica de agrupacion de regiones
plot(base_final_rural_agregada_con_geom[,"prop_pobreza"]) 
base_final_rural_agregada_sin_geom[,c("Region","prop_pobreza")] # polygon para amazonia, polygon para sierra y multipolygon para costa?

# graficas simples
plot(base_final_rural[,"tasa_desem"])
plot((base_final_rural %>% filter((DPA_DESPRO!="GALAPAGOS")))[,"tasa_desem"])

## graficos agrupados
plot(base_final_rural_agregada_con_geom[,"HOMICIDIO"]) 
plot(base_final_rural_agregada_con_geom[,c("Delitos",
                                           "prop_pobreza")]) 
base_final_rural_agregada_con_geom <- 
  base_final_rural_agregada_con_geom %>% 
  mutate(Delito_perc = (Delitos/`2017`)*100000,
         Muertes_perc = (Muertes/`2017`)*100000)

# se concerva el comporatamiento al tener datos tan agregados no es posible obtener mas detalles
plot(base_final_rural_agregada_con_geom[,c("Delito_perc",
                                           "prop_pobreza")]) 


# 5.2.1 ggplot ----------------------------------------------------------------------------
# ggplot ---> explicacion en presentaciones
(graf_1 <- 
   base_final_rural %>%
   filter(PROVINCIAS != "GALAPAGOS") %>%  ## <--- data
   ggplot() +
   geom_sf( aes(fill = Delitos) ) ) ## <---  geometries & Aesthetics 

names(base_final_rural)

## otros graficos
base_final_rural %>%  ### data 
  ggplot() + ## Aesthetics
  geom_density(aes(x = Delitos)) ## geometries

base_final_rural %>% 
  select(PROVINCIAS, Delitos) %>% 
  arrange(desc(Delitos)) %>% 
  st_drop_geometry() %>% 
  as.data.frame

install.packages("ggthemes")
library(ggthemes)
## utilizar una paleta de colores personalizada

base_final_rural %>% 
  ggplot(aes(Delitos)) + 
  geom_density()

(graf_2 <- 
    graf_1 +
    scale_fill_viridis_c(
      trans = "log",
      alpha = 0.7, # es una especificación de color 
      option = 'inferno',
      direction = -1
      ) + #### formato de colores
    theme_minimal()) ### tema del grafico

(graf_3 <- 
    graf_2 +
    labs(title = "Mapa de los tres principales delitos",
         fill="# delitos",
         x="Longitud",
         y="Latitud"
    )) #### son los titulos 

(graf_4 <- 
    graf_3 + 
    theme(
      axis.title.y = element_text(size = rel(1.2), angle = 90), ## caracteristicas titulo y
      axis.title.x = element_text(size = rel(1.3), angle = 0), ## caracteristicas titulo x
      
      plot.title = element_text(size = rel(1.5)), ## caracteristicas titulo  
      axis.text = element_text(size = rel(1.5)), ## texto interno del gráfico
      
      legend.title = element_text(size = rel(1.5)), ## titulo de la caja de color
      legend.text = element_text(size = rel(1.1)), ## texto de la caja de intensidad de color 
      
      legend.position = c(.99, .99), ## Posicion de la caja de color
      legend.justification = c("right", "top"), ## posicion de la caja de color
      legend.box.just = "right", ##ajuste general de la caja de color 
      legend.margin = margin(6, 6, 6, 6) ## margenes
    ))

plotly::ggplotly(graf_4)

# hallazgo de centroides para poder ubicar etiquetas o algumentos adicionales
crs1 <- st_crs(Provincias)
crs1$input
Provincias <- st_transform(Provincias, crs = 4326)
crs2 <- st_crs(Provincias)
crs2$input
## centros 
centros <- as.data.frame(st_centroid(Provincias[,c("DPA_DESPRO","geometry")]))


## depuracion de coordenadas espaciales por medio de funciones regulares
centros[1,2]
centros1 <- centros %>%
  mutate(geometry = as.character(geometry),
         geometry = gsub("\\,","",geometry),
         geometry = gsub("\\)|","",geometry),
         geometry = gsub("\\(|","",geometry),
         geometry = gsub("\\c","",geometry),
         x = str_sub(geometry,1,17),
         y = str_sub(geometry,18,37), 
         lon.new = as.numeric(x),
         Lat.new = as.numeric(y))

## no funciona porque estamos trabajando con data.frame dado que select matiene el componete espacial
centros <- centros %>% 
  select(geometry) %>% 
  st_coordinates()

## si funciona porque estamos solo quedandonos el la geomtría espacial 
centros <- centros %>% 
  pull(geometry) %>% 
  st_coordinates() %>% 
  as.data.frame()

## Centriodes de sfc
Provincias$centro_x <- centros$X
Provincias$centro_y <- centros$Y

base_final_rural$centro_x <- centros$X
base_final_rural$centro_y <-  centros$Y


## nuevos graficos intento 1 NO FUNCIONA POR QUE NO TIENE CRS DEFINIDO CORRECTAMENTE
base_final_rural %>%
  filter(PROVINCIAS != "GALAPAGOS") %>%  ## <--- data
  ggplot() +
  
  geom_sf(aes(fill = Delitos)) + ## <---  Aesthetics & geometries 
  
  scale_fill_viridis_c(trans = "log",
                       alpha = 0.7, # alpha
                       #option = 'inferno',
                       direction = -1) + #### formato de colores
  
  geom_text(aes(x = centro_x, y =  centro_y,
                label = 
                  Delitos
  ), size =5,
  col= "black",
  fontface = "bold") +
  
  theme_minimal()+ ### tema del grafico
  
  labs(title = 
         "Gráfico 1: Mapa de número de personas con educación *****",
       fill="Nivel de educacion ****",
       x="",
       y=""
  ) + #### son los titulos 
  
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

# grafico correcto por cambio de crs --- correr
crs_rural <- st_crs(base_final_rural)
crs_rural$input
base_final_rural <- st_transform(base_final_rural, crs = 4326)
crs_rural <- st_crs(base_final_rural)
crs_rural$input

# grafico que ya tiene definido el crs
( graf_ploty <- 
    ## nuevos graficos
    base_final_rural %>%
    filter(PROVINCIAS != "GALAPAGOS") %>%  ## <--- data
    ggplot() +
    
    geom_sf(aes(fill = Delitos)) + ## <---  Aesthetics & geometries 
    
    geom_text( ##ggrpel
      aes(x = centro_x-0.095
          , y =  centro_y-0.095
          ,label =  Delitos ), 
      size =3.5,
      col= "black",
      fontface = "bold") +
    
    
    # geom_point(aes(x = centro_x-0.095
    #                , y =  centro_y-0.095
    #                , size = Muertes
    # ), colour = "blue2", alpha = 0.7) +
    
    scale_fill_viridis_c(trans = "log",
                         alpha = 0.7, # alpha
                         option = 'inferno',
                         direction = -1) + #### formato de colores
    
    theme_minimal()+ ### tema del grafico
    
    labs(title = 
           "Gráfico 1: Mapa de número de personas con educación *****",
         fill="Nivel de educacion ****",
         x="",
         y=""
    ) + #### son los titulos 
    
    theme(
      axis.title.y = element_text(size = rel(1.2), angle = 90),
      axis.title.x = element_text(size = rel(1.3), angle = 0),
      axis.title = element_text(size = rel(1.7)),
      
      plot.title = element_text(size = rel(1.5)),
      axis.text = element_text(size = rel(1.5)),
      
      legend.text = element_text(size = rel(1.1)),
      legend.title = element_text(size = rel(1.1)),
      
      # enrejado 
      panel.grid.major = element_line(color = gray(0.5), 
                                      linetype = "dashed", 
                                      size = 0.5),
      ## fondo de mapa
      panel.background = element_rect(fill = "aliceblue") 
      
    ))+
  ## tamaño de barra de kilometros
  annotation_scale(location = "bl", width_hint = 0.4) + 
  ## estrella de norte
  annotation_north_arrow(location = "bl", which_north = "true", 
                         pad_x = unit(0.4, "in"), pad_y = unit(0.5, "in"),
                         style = north_arrow_fancy_orienteering)



plotly::ggplotly(graf_ploty)

data("world")

world %>%
  ggplot() + 
  geom_sf()

install.packages("rmapshaper")

## grafico con mundo no adaptado para las particularides del Ecuador
( graf_ploty <- 
    ## nuevos graficos
    base_final_rural %>%
    filter(PROVINCIAS != "GALAPAGOS") %>%  ## <--- data
    
    rmapshaper::ms_simplify(keep = 0.001,
                            keep_shapes = TRUE) %>% 
    ggplot() +
    
    geom_sf(data = world %>% 
              filter(name_long %in% c("Peru","Colombia"))) +
    
    geom_sf(aes(fill = Delitos)) + ## <---  Aesthetics & geometries 
    
    scale_fill_viridis_c(trans = "log",
                         alpha = 0.7, # alpha
                         #option = 'inferno',
                         direction = -1) + #### formato de colores
    
    geom_text(aes(x = centro_x+0.055#+0.5#+5
                  , y =  centro_y+0.055#+0.5#+5
                  ,label = 
                    Delitos
    ), size =5,
    col= "black",
    fontface = "bold") +
    
    theme_minimal()+ ### tema del grafico
    
    labs(title = 
           "Gráfico 1: Mapa de número de personas con educación *****",
         fill="Nivel de educacion ****",
         x="",
         y=""
    ) + #### son los titulos 
    
  coord_sf(xlim = c(-82, -75), ylim = c(-5, 1.5), expand = FALSE) + # <--- limitacion de grafico
    
    annotation_scale(location = "bl", width_hint = 0.4) + ## tamaño de barra de kilometros
    annotation_north_arrow(location = "bl", which_north = "true", 
                           pad_x = unit(0.4, "in"), pad_y = unit(0.5, "in"),
                           style = north_arrow_fancy_orienteering) +
    theme(
      axis.title.y = element_text(size = rel(1.2), angle = 90),
      axis.title.x = element_text(size = rel(1.3), angle = 0),
      axis.title = element_text(size = rel(1.7)),
      
      plot.title = element_text(size = rel(1.5)),
      axis.text = element_text(size = rel(1.5)),
      
      legend.text = element_text(size = rel(1.1)),
      legend.title = element_text(size = rel(1.1)),
      
      panel.grid.major = element_line(color = gray(0.5), 
                                      linetype = "dashed", size = 0.5), # enrejado 
      panel.background = element_rect(fill = "aliceblue") ## fondo de mapa
      
    ))

## traemos un shp que se adapta más a las particularidades del Ecuador
setwd(repositorio_provincias) ### como buscar shp 
mapa_mundo <- read_sf("Paises_Mundo.shp")
mapa_mundo <- mapa_mundo %>% 
  filter(PAÍS %in% c("Perú","Colombia"))

## volvemos a graficar con estos dos nuevos graficos 
( graf_nuevo_planeta1 <- 
    ## nuevos graficos
    base_final_rural %>%
    filter(PROVINCIAS != "GALAPAGOS") %>%  ## <--- data
    ggplot() +
    
    geom_sf(aes(fill = 
                  Delitos
                #prop_edad_delinquir
    )) + ## <---  Aesthetics & geometries 
    
    geom_sf(data = mapa_mundo %>% 
              filter(PAÍS %in% c("Perú","Colombia")) , 
            fill = "antiquewhite1") + # <<<------ parte nueva (capa nueva)
    
    scale_fill_viridis_c(trans = "log",
                         alpha = 0.7, # alpha
                         #option = 'inferno',
                         direction = -1) + #### formato de colores
    
    geom_text(aes(x = centro_x+0.055#+0.5#+5
                  , y =  centro_y+0.055#+0.5#+5
                  ,label = 
                    Delitos
                  #round(prop_edad_delinquir)
    ), size =5,
    col= "black",
    fontface = "bold") +
    
    theme_minimal()+ ### tema del grafico
    
    labs(title = 
           "Gráfico 1: Mapa de número de personas con educación *****",
         fill="Nivel de educacion ****",
         x="",
         y=""
    ) + #### son los titulos 
    coord_sf(xlim = c(-82, -75), ylim = c(-5, 1.5), expand = FALSE) +
    
    annotation_scale(location = "bl", width_hint = 0.3) + ## tamaño de barra de kilometros
    annotation_north_arrow(location = "bl", which_north = "true", 
                           pad_x = unit(0.4, "in"), pad_y = unit(0.5, "in"),
                           style = north_arrow_fancy_orienteering)+
    theme(
      axis.title.y = element_text(size = rel(1.2), angle = 90),
      axis.title.x = element_text(size = rel(1.3), angle = 0),
      axis.title = element_text(size = rel(1.7)),
      
      plot.title = element_text(size = rel(1.5)),
      axis.text = element_text(size = rel(1.5)),
      
      legend.text = element_text(size = rel(1.1)),
      legend.title = element_text(size = rel(1.1)),
      
      panel.grid.major = element_line(color = gray(0.5), 
                                      linetype = "dashed", size = 0.5), # enrejado 
      panel.background = element_rect(fill = "aliceblue") ## fondo de mapa
      
    ))

cowplot::plot_grid(graf_nuevo_planeta1,graf_nuevo_planeta2,nrow = 1)

plotly::ggplotly(graf_nuevo_planeta2)


