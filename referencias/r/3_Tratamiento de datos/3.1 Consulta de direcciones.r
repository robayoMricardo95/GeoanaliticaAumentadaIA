
# Objetivo: Depurar (lo que más se pueda) direcciones de cajeros
# 1. Set up & input ====

rm(list = ls())

library(readr)
library(readxl)
library(stringr)
library(dplyr)


wd1 = "C:/Users/rrobayo/Documents/Varios/See/CursoDatosEspaciales_16oct2023/5. Material/Data Points"
setwd(wd1)
dir()

Agencias_competencia <- readxl::read_excel("Cajeros_2020.xlsx")
Agencias_competencia$ID.temp <- 1:dim(Agencias_competencia)[1] 
### muestra n=100 para ejemplo
set.seed(0)
n = 150
muestra <- sample(Agencias_competencia$ID.temp,size=n,replace=FALSE)

Agencias_competencia <- Agencias_competencia[muestra,] 
str(Agencias_competencia)
names(Agencias_competencia)[9] <- "dir_man_dep"
# DEPURACIÓN ====
Agencias_competencia$dir_man_depResp <- Agencias_competencia$dir_man_dep ## almacenamos un respaldo
Agencias_competencia$dir_man_dep <- toupper(Agencias_competencia$dir_man_dep) ## mayusculas todas la palabras

## SN S/N
str_replace_all("asda.asdfasd", "s", "1")

Agencias_competencia$dir_man_dep <- str_replace_all(Agencias_competencia$dir_man_dep,
                                                    " SN | S/N | ^SN | ^S/N | SN$| S/N$|^SN$|^S/N$", " ")
## NO.
Agencias_competencia$dir_man_dep <- str_replace_all(Agencias_competencia$dir_man_dep, " NO//. ", " ")

## poner espacio despues del punto
str_replace_all("asda.asdfasd", "\\.", "\\. ")

Agencias_competencia$dir_man_dep <- str_replace_all(Agencias_competencia$dir_man_dep,"\\.","\\. ")

## quitar espacios 2+
str_replace_all("asda      asdfasd"," +"," ")
Agencias_competencia$dir_man_dep <- str_replace_all(Agencias_competencia$dir_man_dep," +"," ")

## espacios al comienzo y final
trimws(" asda    asdfasd   ")
Agencias_competencia$dir_man_dep <- trimws(Agencias_competencia$dir_man_dep)

# Preparación de variable única limpia:
## Si Principal y Transversal son igual elimino transversal! (otra vez)
Agencias_competencia <- 
  Agencias_competencia %>% 
  mutate(dir_clean = str_c(Provincia, Ciudad, dir_man_dep,sep = ", "))

Agencias_competencia$dir_clean <- str_replace_all(Agencias_competencia$dir_clean," Y ,| Y,", ",")

Agencias_competencia$dir_clean <- str_replace_all(Agencias_competencia$dir_clean," - ", " ")

Agencias_competencia$dir_clean <- str_replace_all(Agencias_competencia$dir_clean," +", " ")

Agencias_competencia$dir_clean <- str_replace_all(Agencias_competencia$dir_clean," , ", ", ")

## Reemplazamos comas dobles
Agencias_competencia$dir_clean <- str_replace_all(Agencias_competencia$dir_clean, ",(,)*", ",")

## Reemplazamos caracteres especiales en general!
Agencias_competencia$dir_clean <- chartr("ÁÉÍÓÚ", "AEIOU", Agencias_competencia$dir_clean)
Agencias_competencia$dir_clean <- chartr("ÀÈÌÒÙ", "AEIOU", Agencias_competencia$dir_clean)

revision_mejoras <- Agencias_competencia[,c("dir_clean","dir_man_dep","dir_man_depResp")] %>% as.data.frame()

install.packages("ggmap")
library(ggmap)

## ampliar el explorador de archivos
## correr credencial
## borrar consola
## mostrar codigo a clase

api_key <- Sys.getenv("GOOGLE_API_KEY")  # la clave va en .env, nunca en el codigo

register_google(api_key, write = TRUE)

Agencias_competencia %>% as.data.frame() %>% head()

Agencias_competencia <- Agencias_competencia %>% mutate_geocode(dir_man_dep)
rio::export(Agencias_competencia,"Agencias_competencia.xlsx")


# paginas expresiones regulares ------------------------------------------------------
# https://rpubs.com/ydmarinb/429756#:~:text=Que%20son%20las%20expresiones%20regulares,caracteres%20u%20operaciones%20de%20sustituciones.
# http://griverorz.net/big-data/06-text-analysis/01-intro-regex.nb.html


