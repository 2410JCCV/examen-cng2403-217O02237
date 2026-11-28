# Arquitectura propuesta para llevar el portal a un clúster

La propuesta mantiene el portal como una imagen inmutable de Nginx y lo despliega en un
clúster con un plano de control, dos nodos de trabajo, tres réplicas y un servicio que
reparte el tráfico. No se instala Kubernetes en el equipo: el esquema es conceptual.

![Esquema de arquitectura](arquitectura.png)

## Componentes

| Componente | Función |
|---|---|
| Plano de control | Recibe el estado deseado, programa las réplicas y vigila la salud del clúster. |
| Nodo de trabajo 1 | Ejecuta réplicas del portal y reporta su estado al plano de control. |
| Nodo de trabajo 2 | Ejecuta réplicas del portal y ofrece capacidad de respaldo. |
| Servicio | Punto de entrada estable que distribuye las peticiones entre las réplicas disponibles. |
| Réplicas R1, R2 y R3 | Tres instancias del mismo contenedor `portal-analisis:217O02237`. |

## Flujo de tráfico

```text
Usuario / navegador
        |
        v
   [ Servicio ]  (balanceo de carga)
     /   |   \
    v    v    v
  [R1] [R2] [R3]
   |     |     |
 [Nodo 1]   [Nodo 2]
        ^
        |
 [ Plano de control ]
```

## Reubicación ante falla

Si falla el **Nodo de trabajo 1**, el plano de control detecta que las réplicas R1 y R3
dejan de responder. Como el Nodo de trabajo 2 todavía tiene capacidad disponible, el
programador crea una réplica de reemplazo (**R3'**) en ese nodo y el servicio retira a las
réplicas caídas de sus destinos. El servicio sigue atendiendo con R2 y, en cuanto R3'
está lista, vuelve a repartir el tráfico entre ambas. El resultado es que el portal no se
detiene y la capacidad se recupera sin intervención manual.

```text
Antes:   Nodo 1 [R1] [R3]     Nodo 2 [R2]
Falla:   Nodo 1 [X]  [X]      Nodo 2 [R2]
Después: Nodo 1 (sin capacidad)   Nodo 2 [R2] [R3']
```

## Decisiones de diseño

- La imagen se etiqueta con una versión identificable para poder revertir un despliegue.
- Las réplicas no guardan estado: el HTML viaja dentro de la imagen, así que cualquiera
  puede atender una petición.
- El servicio es el único punto de entrada; los usuarios no conocen la IP de cada réplica.
- Las sondas de salud permiten al plano de control saber si una réplica debe recibir
  tráfico o si debe reemplazarse.
- En un entorno real se agregarían límites de recursos, registro centralizado y métricas.
