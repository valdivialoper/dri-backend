# DRI API: Guía de estilo

Esta guía pretende estandarizar el desarrollo de la API y manejar un estilo común entre los desarrolladores implicados.

Para el desarrollo de esta guía se tomaron como referencia los consejos que se reflejan en:

* #### [RESTful web API design](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)

> Todos los materiales listados anteriormente son elementos que se toman en cuenta durante las revisiones de código.

### Indice de contenidos

<!-- TOC -->

* [DRI API: Guía de estilo](#dri-api-guía-de-estilo)
    * [Indice de contenidos](#indice-de-contenidos)
    * [Models](#models)
        * [DO organizar los modelos en un paquete separados por archivos independientes.](#do-organizar-los-modelos-en-un-paquete-separados-por-archivos-independientes)
        * [DO especificar nombre de las columnas](#do-especificar-nombre-de-las-columnas)
        * [DO especificar nombre a las tablas](#do-especificar-nombre-a-las-tablas)
        * [DO agregar una descripción a los modelos](#do-agregar-una-descripción-a-los-modelos)
        * [DO pluralizar el nombre de las tablas: _personas_, _proyectos_,
          _anexos_,](#do-pluralizar-el-nombre-de-las-tablas-_personas_-_proyectos_-_anexos_)
        * [DO especificar un prefijo a los nombres de las tablas en correspondencia con el dominio.](#do-especificar-un-prefijo-a-los-nombres-de-las-tablas-en-correspondencia-con-el-dominio)
        * [DO especificar _verbose_name_ y
          _plural_verbose_name_ a los modelos](#do-especificar-_verbose_name_-y-_plural_verbose_name_-a-los-modelos)
        * [DO utilizar nombres en español para la nomenclatura de las columnas, tablas, nombres humanizados, etc..](#do-utilizar-nombres-en-español-para-la-nomenclatura-de-las-columnas-tablas-nombres-humanizados-etc)
        * [DO utilizar snake_case para los nombres de columnas y tablas.](#do-utilizar-snake_case-para-los-nombres-de-columnas-y-tablas)
        * [DO implementar metodo \_ \_str\_ \_](#do-implementar-metodo-_-_str_-_)
        * [DO crear modelos explícitos para las relaciones
          `Many-To-Many`](#do-crear-modelos-explícitos-para-las-relaciones-many-to-many)
        * [Do especificar el atributo related_name a las relaciones](#do-especificar-el-atributo-related_name-a-las-relaciones)
        * [DO utilizar @property methods para atributos derivables o calculables.](#do-utilizar-property-methods-para-atributos-derivables-o-calculables)
        * [DO garantizar restricciones de integralidad de los datos con el uso de los constraints como alternativa a las llaves compuestas.](#do-garantizar-restricciones-de-integralidad-de-los-datos-con-el-uso-de-los-constraints-como-alternativa-a-las-llaves-compuestas)
    * [Managers](#managers)
        * [DO organizar los managers en archivos independientes.](#do-organizar-los-managers-en-archivos-independientes)
        * [DO encapsular consultas frecuentes en métodos](#do-encapsular-consultas-frecuentes-en-métodos)
    * [Serializers](#serializers)
        * [DO organizar los serializers en archivos independientes](#do-organizar-los-serializers-en-archivos-independientes)
        * [DO incorporar campos adicionales a los modelos mediante SerializerMethodField](#do-incorporar-campos-adicionales-a-los-modelos-mediante-serializermethodfield)
        * [DO restringir los valores de coma flotante a dos lugares decimales](#do-restringir-los-valores-de-coma-flotante-a-dos-lugares-decimales)
    * [ViewSets](#viewsets)
        * [DO implementar las vistas usando ViewSets en lugar de ApiView](#do-implementar-las-vistas-usando-viewsets-en-lugar-de-apiview)
        * [DO organizar las vistas en archivos individuales.](#do-organizar-las-vistas-en-archivos-individuales)
        * [DO emplear la API DefaultRouter para exponer las rutas de los viewsets.](#do-emplear-la-api-defaultrouter-para-exponer-las-rutas-de-los-viewsets)
        * [DO mapear serializer contra acción.](#do-mapear-serializer-contra-acción)
        * [DO lanzar excepciones en lugar de retornar respuestas con códigos de error.](#do-lanzar-excepciones-en-lugar-de-retornar-respuestas-con-códigos-de-error)
    * [Documentación de la API: drf-spectacular](#documentación-de-la-api-drf-spectacular)
        * [DO extender el esquema de las vistas](#do-extender-el-esquema-de-las-vistas)
        * [DO extender el schema de los campos en los serializers](#do-extender-el-schema-de-los-campos-en-los-serializers)

<!-- TOC -->

## Models

De acuerdo con la doc de [Django](https://docs.djangoproject.com/en/5.0/) los modelos o
_[models](https://docs.djangoproject.com/en/5.0/topics/db/models/)_ son la fuente única y definitiva de información
sobre tus datos. Contiene los campos y comportamientos esenciales de los datos que se almacenan. Estos archivos definen
la estructura de las relaciones en la base de datos; haciéndole corresponder una tabla específica. Teniendo en cuenta lo
anterior se consideran elementos críticos en la arquitectura del sistema, por lo que se hace necesario un tratamiento
diferenciado.

La base de datos es **más importante** que el framework o marco de trabajo que la manipule.

#### DO organizar los modelos en un paquete separados por archivos independientes.

![img.png](docs/imgs/img2.png)

> Los modelos se trabajarán sobre un paquete de python. En lugar de manejar un módulo _models.py_ se crea en cada
> aplicación un paquete _models_
> y se manejarán los modelos en archivos independientes. Consulta
> la [doc](https://docs.djangoproject.com/en/5.0/topics/db/models/#organizing-models-in-a-package) para más información.


Para garantizar que Django detecte los modelos estos se deben importar en el archivo `__init__.py`, utilizando
importaciones relativas.

#### DO especificar nombre de las columnas

Django suele especificar un nombre por defecto a
las [columnas](https://docs.djangoproject.com/en/5.0/ref/models/fields/#db-column)
y [tablas](https://docs.djangoproject.com/en/5.0/ref/models/options/#table-names) que generan los modelos. Para ampliar
más sobre el tema
consulta [este](https://docs.djangoproject.com/en/5.0/ref/models/fields/#module-django.db.models.fields) epígrafe de la
doc. El comportamiento por defecto acopla el framework con la base de datos haciendo que cualquier cambio en el estado
de los modelos se vea reflejado en la base de datos esto es un _NO NO_. Para ello

```python

from django.db import models


class MyModel(models.Model):
    name = models.TextField(db_column="nombre")

```

> La propiedad _db_column_ siempre de última en las campos.

#### DO especificar nombre a las tablas

```python

from django.db import models


class ModelA(models.Model):
    name = models.TextField(db_column="nombre")

    class Meta:
        db_table: "app_models_a"
```

#### DO agregar una descripción a los modelos

No basta solamente con nombrar las clases modelos con nombres descriptivos en ocasiones se hace necesario por la
complejidad del negocio y el cúmulo de contribuyentes involucrados que los modelos tengan una descripción de la
información que manejan

```python

from django.db import models


class ModelA(models.Model):
    """
    Representa un modelo de ejemplo descrito correspondientemente
    según indica la guía de estilos.
    No hagamos enojar a los maintainers y trabajemos consecuentemente.
    Gracias XD
    """
    name = models.TextField(db_column="nombre")

    class Meta:
        db_table: "app_models_a"
```

> En ocasiones puede ser útil añadir una descripción a los campos. Solo en casos donde no quede evidente la información
> que se recoge en el mismo. No abusar de lo obvio!

```python

from django.db import models


class ModelA(models.Model):
    ...
    name = models.TextField("Nombre de la persona", db_column="nombre")
    ...
```

#### DO pluralizar el nombre de las tablas: _personas_, _proyectos_, _anexos_,

_resultados_...etc

#### DO especificar un prefijo a los nombres de las tablas en correspondencia con el dominio.

> ![img.png](docs/imgs/img.png)

Con esto se mejora la legibilidad de las tablas y facilita la gestión a nivel de datos

#### DO especificar _verbose_name_ y _plural_verbose_name_ a los modelos

```python

from django.db import models


class ModelA(models.Model):
    name = models.TextField(db_column="nombre")

    class Meta:
        db_table: "app_models_a"
        verbose_name: "Modelo A"
        verbose_name_plural: "Modelos A"
```

#### DO utilizar nombres en español para la nomenclatura de las columnas, tablas, nombres humanizados, etc..

Es una práctica interesante mantener la capa de datos con nombres en español mientras se escribe el código en inglés.
Mantén la consistencia en tus nombres en español en toda la capa de datos de tu proyecto. Esto hará que el código sea
más coherente y fácil de entender.

#### DO utilizar snake_case para los nombres de columnas y tablas.

Utilizar snake_case para los nombres de columnas y tablas es una práctica común y recomendada en el desarrollo de bases
de datos, ya que facilita la legibilidad y la consistencia en el código. Aquí tienes algunas pautas para aplicar esta
recomendación:

* Nombres de columnas: Utiliza snake_case para nombrar las columnas de tus tablas en la base de datos. Esto implica
  escribir todas las letras en minúscula y separar las palabras con guiones bajos.


* Nombres de tablas: Aplica la misma convención de snake_case para nombrar tus tablas. Esto significa que los nombres de
  las tablas también deberían estar en minúsculas y separados por guiones bajos.


* Consistencia: Mantén la misma convención de snake_case en todos los nombres de columnas y tablas de tu base de datos
  para garantizar la consistencia en todo el esquema. Esto facilitará la lectura y comprensión del código, especialmente
  cuando se trabaja con bases de datos complejas con múltiples tablas y relaciones.


* Evita abreviaturas ambiguas: Aunque snake_case es preferible para la legibilidad, evita usar abreviaturas demasiado
  ambiguas en los nombres de columnas y tablas. Es importante que los nombres sean descriptivos y claros para cualquier
  persona que lea el código.

#### DO implementar metodo \_ \_str\_ \_

Este método define cómo se debe representar una instancia de tu modelo como una cadena de caracteres. El
método `__str__`
es una función especial en Python que se llama cuando se convierte una instancia de un objeto a una cadena de caracteres
utilizando la función `str()`. Su propósito es proporcionar una representación legible de la instancia, generalmente
incluyendo información relevante sobre el objeto.

En el contexto de Django, el método `__str__` se utiliza principalmente para facilitar la lectura y depuración del
código.
Al definir este método en tus modelos, puedes asegurarte de que las instancias de tus modelos se muestren de manera
significativa en la interfaz de administración de Django y en cualquier otro lugar donde se utilicen conversiones a
cadena de caracteres.

```python

from django.db import models


class Person(models.Model):
    ...

    name = models.TextField(db_column="nombre")

    def __str__(self):
        return self.name

    ...
```

> Se recomienda el uso del operador f-string en caso que sea necesario concatenar cadenas de caracteres en el método _
_str__. Los
> f-strings son una forma más legible y eficiente de formatear cadenas de caracteres.

```python

from django.db import models


class Person(models.Model):
    ...

    name = models.TextField(db_column="nombre")
    age = models.IntegerField(db_column="edad")

    def __str__(self):
        return f"{self.name} (f{self.age} años)"

    ...
```

#### DO crear modelos explícitos para las relaciones `Many-To-Many`

Al especificarle a un modelo un campo de tipo `ManyToMany` (`models.ManyToMany(ModelB)`) Django crea una relación a
nivel de datos que contiene la llave primaria de ambos modelos más una llave subrogada. Para evitar que Django gestione
implicitamente este tipo de relación se recomienda crear una explícita.

```python
from django.db import models


class Person(models.Model):
    id = models.BigAutoField(primary_key=True, db_column="id_persona")
    name = models.TextField(db_column="nombre")
    projects = models.ManyToManyField("Project", through="PersonProjectMembership")

    class Meta:
        db_table: "app_personas"
        verbose_name: "Persona"
        verbose_name_plural: "Personas"


class Project(models.Model):
    id = models.BigAutoField(primary_key=True, db_column="id_proyecto")
    name = models.TextField(db_column="nombre")
    members = models.ManyToManyField("Person", through="PersonProjectMembership")

    class Meta:
        db_table: "app_proyectos"
        verbose_name: "Proyecto"
        verbose_name_plural: "Proyectos"


class PersonProjectMembership(models.Model):
    person = models.ForeignKey(Person, on_delete=models.CASCADE, db_column='id_persona')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, db_column='id_proyecto')

    class Meta:
        db_table: "app_personas_proyectos"
        verbose_name: "Persona en Proyecto"
        verbose_name_plural: "Personas en Proyectos"
```

#### Do especificar el atributo related_name a las relaciones

El atributo
_[related_name](https://docs.djangoproject.com/en/5.0/ref/models/fields/#django.db.models.ForeignKey.related_name)_ de
los campos que especifican relaciones ([_Relationship
fields_](https://docs.djangoproject.com/en/5.0/ref/models/fields/#module-django.db.models.fields.related)) es el nombre
que se utilizará para la relación entre el objeto relacionado y éste.

En la [documentación](https://docs.djangoproject.com/en/5.0/topics/db/queries/#following-relationships-backward) exponen
varios ejemplos de como manejar modelos relacionados con el uso de este atributo para modificar el nombre de la
relación.

#### DO utilizar @property methods para atributos derivables o calculables.

Utilizar métodos decoradores @property en Python es una práctica recomendada cuando necesitas calcular o derivar valores
de atributos en tus clases. Esto proporciona una forma elegante de acceder a estos valores como si fueran atributos
simples, mientras que en realidad, se están calculando dinámicamente.

 ```python

from django.db import models


class Person(models.Model):
    ...

    first_name = models.TextField(db_column="nombre")
    last_name = models.IntegerField(db_column="apellidos")

    @property
    def full_name(self):
        return f"{self.name} {self.last_name}"

    ...
```

> Limitar el uso de estos métodos para determinar valores que dependan ÚNICAMENTE de otros atributos contenidos en el
> modelo. Esto garantiza una alta cohesión propiciando que los métodos @property se utilicen de manera coherente y se
> adhieran al principio de
> responsabilidad única.
>

#### DO garantizar restricciones de integralidad de los datos con el uso de los constraints como alternativa a las llaves compuestas.

Django presenta
una [limitante](https://django.readthedocs.io/en/stable/faq/models.html#do-django-models-support-multiple-column-primary-keys)
en su ORM respecto a las llaves compuestas: no las soporta. La alternativa que se emplea en el proyecto para lidiar con
este lastre es especificar una llave primaria "simple" y definir una restricción de unicidad sobre aquellos campos
que serían las componentes de la llave.

```python
class PersonProjectMembership(models.Model):
    id = models.BigAutoField(primary_key=True, db_column='id_persona_proyecto')
    person = models.ForeignKey(Person, on_delete=models.CASCADE, db_column='id_persona')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, db_column='id_proyecto')

    class Meta:
        db_table: "app_personas_proyectos"
        verbose_name: "Persona en Proyecto"
        verbose_name_plural: "Personas en Proyectos"
        constraints = [
            models.UniqueConstraint(
                fields=["person", "project"],
                name="unique_person_project",
            )
        ]
```

En el ejemplo anterior se garantiza desde el nivel de datos que no existan registros con combinaciones de `id_persona`
e `id_proyecto` repetidas.

## Managers

Según la documentación de Django el atributo más importante de un modelo es `objects`. Este atributo responde a una
instancia de la clase [Manager](https://docs.djangoproject.com/en/5.0/topics/db/managers/#django.db.models.Manager).
Esta
es la interfaz a
través de la
cual las operaciones de consulta se proporcionan a los modelos y se utiliza para recuperar las
instancias de la base de datos.

Con el propósito de garantizar una separación de responsabilidades entre la lógica de negocio referente a las consultas
y las entidades (`models`) se emplean estas interfaces directamente y se prescinde su acceso por medio de
los `models`, via `Model.objects`.

Para ello es necesario implementar una clase `Manager` especifica para cada clase `Model`.

La clase base de la cual extienden todos los managers es la siguiente:

```python
from typing import T

from django.db.models import Manager


class ModelManager(Manager):
    def __init__(self) -> None:
        temp = self.model
        super().__init__()
        self.model = temp

    def __init_subclass__(cls, model: T) -> None:
        cls.model = model
        return super().__init_subclass__()
```

El método `__ init_subclass__` es un método especial en Python que se llama automáticamente cuando una subclase (una
clase que hereda de otra) es creada. Este método se utiliza para personalizar la creación de subclases y puede ser
útil
para establecer ciertas configuraciones o realizar acciones específicas cuando se crea una nueva subclase.
Para este caso particular toma un parámetro model de tipo genérico `T`. Cuando se crea una subclase de `ModelManager`,
este método se ejecutará y establecerá el atributo `model` de la
subclase en el valor pasado como argumento. Esto significa que cualquier subclase de `ModelManager` tendrá un atributo
`model` que puede ser utilizado para referenciar al modelo asociado.

La implementación de la clase Manager para el modelo `Person` sería de la siguiente forma:

```python
from core.models.model_manager import ModelManager



class PersonManager(ModelManager, model=Person):
    pass
```


Con la instancia `PersonManager` podemos realizar las consultas a la bbdd de forma muy similar a como se haría a través
del atributo `objects`. Esta aproximación refleja el principio
de [inversión de control](https://martinfowler.com/bliki/InversionOfControl.html) delegando la lógica de consulta fuera
de los modelos.

```python
from apps.persons.managers.person_manager import PersonManager

PersonManager.all()
...
PersonManager.filter(name__contains="ana")
```

Para la gestión de los managers se propone:

#### DO organizar los managers en archivos independientes.

Similar a la organización de los modelos en archivos independientes cada `ModelManager` debe estar encapsulado en
archivos dentro de un paquete nombrado `managers` que se encuentra en cada paquete aplicación. Cada archivo tiene el
sufijo `_manager`

![img.png](docs/imgs/img3.png)

#### DO encapsular consultas frecuentes en métodos

Aquellas consultas que se repitan en varias vistas se recomienda encapsularlas en métodos dentro de la clase Manager.
Anotar el tipo de dato de cada parámetro y del retorno.

```python
class _PersonManager(ModelManager, model=Person):

    def get_by_identity_card(self, identity_card: str) -> Person | None:
        """

            Parameters
            ----------
            identity_card : str
                numero de carnét de identidad de la persona a buscar

            Returns
            -------
            Person | None
                instancia de persona resultante de la consulta o un valor nulo si no se encontró
        """

        return self.filter(identity_card__startswith=identity_card).first()
```

## Serializers

El término serializar, en ciencias de la computación, consiste en un proceso
de codificación de un objeto con el
fin de transmitirlo a través de una conexión en red como una serie de bytes o en un formato humanamente más legible como
XML o JSON. En resumen implica la transformación del estado de un objeto de un formato de manera que se permita su
transporte y transferencia.

El concepto de `Serializer` es propio de Django Rest Framework. Tomando textualmente de
la [doc](https://www.django-rest-framework.org/api-guide/serializers/#declaring-serializers) de DRF:

_"Los
serializadores permiten convertir datos complejos, como conjuntos de consultas e instancias de modelos, en tipos de
datos nativos de Python que pueden convertirse fácilmente en JSON, XML u otros tipos de contenido. Los serializadores
también proporcionan deserialización, permitiendo que los datos analizados se conviertan de nuevo en tipos complejos,
después de validar primero los datos entrantes."_

Los serializers constituyen un componente crítico en el diseño y funcionamiento de la API. Actúan de "pasarela" ante los
procesos de I/O e inciden directamente en la validación de datos en la capa de aplicación. Son los elementos más
expuestos a cambios y a los que se les dedica gran parte del esfuerzo de implementación.

Ante esto:

#### DO organizar los serializers en archivos independientes

Agrupar los serializers convenientemente en archivos independientes teniendo en cuenta los `viewsets` donde se utilizan
y a los `models` a cuales responden.

Los serializers se organizan en un paquete del mismo nombre `serializers` en la raiz de cada aplicación.

![img.png](docs/imgs/img4.png)

#### DO incorporar campos adicionales a los modelos mediante SerializerMethodField

> "Es un campo de sólo lectura. Obtiene su valor llamando a un método de la clase serializadora a la que está unido. Se
> puede utilizar para añadir cualquier tipo de datos a la representación serializada de su objeto."

Ver más [aquí](https://www.django-rest-framework.org/api-guide/fields/#serializermethodfield).

#### DO restringir los valores de coma flotante a dos lugares decimales

Los valores númericos de tipo coma flotante (_float_) que se empleen para almacenar montos monetarios se truncarán a dos
lugares decimales. Con esto se garantiza que los cálculos se efectúen de acuerdo a las necesidades del negocio.

Para ello se implementó un campo (_field_) en una clase `TruncatedFloatField` que se encuentra en el
paquete `shared/fields.py`

```python
from rest_framework import serializers

from shared.utils import truncate_to_x_decimals


class TruncatedFloatField(serializers.FloatField):
    """
    Campo que representa un valor de coma flotante truncado a una cantidad de decimales específica (por defecto en 2)
    """

    def __init__(self, decimal_places=2):
        """
        :param decimal_places: Cantidad de decimales a truncar
        """
        super().__init__()
        self.decimal_places = decimal_places

    default_error_messages = {
        "incorrect_type": "Tipo de dato incorrecto. Se esperó un float, pero se recibió {input_type}",
        "min_value": "El valor debe ser mayor que 0",
    }

    def to_representation(self, value):
        return value

    def to_internal_value(self, data):

        try:
            data = float(data)
        except ValueError:
            self.fail("incorrect_type")

        if not data > 0:
            self.fail("min_value")

        value = truncate_to_x_decimals(data)

        return value

```

La clase extiende del campo `CharField` para facilitar la deserialización del formato númerico  _####,####.##_

Ejemplo:
"9,500,000.894" -> 9500000.89

```python
class ProgramPostSerializer(ProgramSerializer):
    budget = TruncatedFloatField()
```

Acá se muestra como se emplea el campo para validar el valor de presupuesto (_budget_) de un programa.

## ViewSets

Las vistas o `Views` en Django Rest Framework actúan como _REST Controllers_ o controladores REST cuya funcionalidad
principal es exponer los métodos o acciones de la capa controladora más externa a la API.

El framework Django REST permite combinar la lógica de un conjunto de vistas relacionadas en una única clase, llamada
ViewSet. En otros frameworks también puedes encontrar implementaciones conceptualmente similares llamadas algo así
como 'Recursos' o 'Controladores'.

> Una clase ViewSet es simplemente un tipo de View basado en una clase, que no proporciona ningún manejador de métodos
> como .get() o .post(), y en su lugar proporciona acciones como .list() y .create().
>
> Normalmente, en lugar de registrar explícitamente las vistas de un conjunto de vistas en el urlconf, registrará el
> conjunto de vistas con una clase de enrutador, que determinará automáticamente el urlconf por usted.

Para más información consultar en la [doc](https://www.django-rest-framework.org/api-guide/viewsets/#viewsets)

#### DO implementar las vistas usando ViewSets en lugar de ApiView

Aprovechar las bondades de la api de ViewSets en correlación con las clases `Router` para implementar los endpoints.

#### DO organizar las vistas en archivos individuales.

Los `ViewSets` se agrupan en archivos individuales asociados a el contexto, modelo y funcionalidad que realizan y se
nomenclan usando el prefijo `_viewsets.py`.

> Se nomenclan en plural al igual que los `Serializers` pues en un archivo se pueden organizar varios `ViewSets`.

Estos se ubican en un paquete `views` que se encuentra en la raíz de cada aplicación.

![img.png](docs/imgs/img5.png)

#### DO emplear la API DefaultRouter para exponer las rutas de los viewsets.

El empleo de `ViewSets` sobre la clase `ApiView` permite utilizar la API Router para especificar los patrones de rutas

En el archivo `__init__.py` se importan relativamente todas las vistas de la aplicación

```python
from .person_viewsets import PersonViewSet
```

Las rutas de cada aplicación se organizan en un archivo `urls.py`

Para registrar un `ViewSet` se utiliza la clase `DefaultRouter`.

```python
from rest_framework.routers import DefaultRouter
from myapp import views

person_router = DefaultRouter()

person_router.register(r"persons", views.PersonViewSet)

urlpatterns = [
    path('', include(person_router.urls))
]
```

#### DO mapear serializer contra acción.

En varios escenarios la clase `Serializer` que se emplea en la viewset varía de acuerdo a la acción. Pocas veces suele
coincidir los serializers de entrada (escritura) con los de salida (lectura)

Para atender a estos casos se hace conveniente hacer corresponder a cada acción el serializer correspondiente.
Para ello empleamos el paquete `dauto` que contiene un conjunto de utilidades para DRF.
Una de las utilidades que probee es la clase `ByOperationSerializer`

```python
class ByOperationSerializer:
    """
    Description:
        This class is responsible for determining the appropriate serializer class based on the HTTP request method
        and the action being performed. It extends the GenericViewSet class.

    Returns:
        The serializer class to be used for the current request and action.
    """

    # noinspection PyUnresolvedReferences
    def get_serializer_class(self: viewsets.GenericViewSet):
        old: dict = super().get_serializer_class()
        if hasattr(self, "action") and self.action in old:
            return old.get(self.action)
        elif self.request.method in ["GET", "HEAD", "OPTIONS"]:
            return old.get("read")
        return old.get("write")
```

Esta clase sobreescribe el método `get_serializer_class` de la clase `GenericViewSet`en correspondencia con la acción
que se realice. Un ejemplo de su uso sería el siguiente:

```python
from rest_framework import viewsets
from dauto.drf.viewsets.serializer import ByOperationSerializer


class MyViewSet(ByOperationSerializer, viewsets.GenericViewSet):
    serializer_class = {
        "list": MyViewSetSerializer
        "my_action": MyViewSetCustomSerializer
        "create": MyViewSetPostSerializer
    }
```

> Nota: ByOperationSerializer debe especificarse antes de la clase `viewsets.GenericViewSet` en caso contrario la
> implementación de esta ultima sería la que se emplearía para determinar el serializer debido al orden de resolución de
> los métodos ([MRO](https://www.geeksforgeeks.org/method-resolution-order-in-python-inheritance/)) del lenguaje.

#### DO lanzar excepciones en lugar de retornar respuestas con códigos de error.

Para el tratamiento de errores, validaciones, peticiones incorrectas en los métodos de las acciones lanzar excepciones
de DRF en lugar de retornar una instancia de la clase `Response`

```python
from core.exceptions import BadRequest
from rest_framework.exceptions import NotAcceptable, ValidationError, NotFound

...
raise NotFound(
    {
        "code": "model_not_found",
        "detail": "No se encontró el modelo"
    }
)
...

```

> Siempre devolver en el cuerpo de la excepción un `code` en inglés y un mensaje en `detail` en español.

DRF maneja la captura de sus excepciones y muestra el mensaje correspondiente en la respuesta

## Documentación de la API: drf-spectacular

La documentación de la API es crucial para cualquier proyecto de desarrollo de software, ya que proporciona una
referencia clara y completa sobre cómo interactuar con la API. En el contexto de Django Rest Framework (DRF), una
herramienta valiosa para esta tarea es [drf-spectacular](https://drf-spectacular.readthedocs.io/en/latest/readme.html).
drf-spectacular es una biblioteca que automatiza la generación
de documentación de API a partir de las vistas y serializadores de DRF. Además tiene un conjunto de decoradores que
permite extender la generación de la documentación. Para más información sobre la documentación de la API consultar
en [Swagger Hub](https://swagger.io/docs/specification/about/) y un
_playground_ [Swagger Editor](https://editor.swagger.io/)

* Recurso en [DOCUMENTANDO UN API CON SWAGGER](https://antoniofernandez.com/documentar-api-swagger/).

#### DO extender el esquema de las vistas

```python
from drf_spectacular.utils import extend_schema_view, extend_schema


@extend_schema_view(
    list=extend_schema(
        tags=["Sistema de Programas y Proyectos (SPP)"],
        description="Lista, filtra y busca los proyectos registrados en el programa.",
        summary="Lista, filtra y busca los proyectos registrados en el programa.",
        parameters=[
            OpenApiParameter(
                name="search",
                description="Criterio de búsqueda de la persona",
                type=str,
            ),
            OpenApiParameter(
                name="classification",
                description="Clasificación del proyecto",
                type=str,
            ),
            OpenApiParameter(
                name="status", description="Estado del proyecto", type=str
            ),
            OpenApiParameter(
                name="entity",
                description="Identificador de una entidad asociada al proyecto",
                type=int,
            ),
        ],
    ),
    create=extend_schema(
        tags=["Sistema de Programas y Proyectos (SPP)"],
        description="Registra un proyecto en el programa.",
        summary="Registra un proyecto en el programa.",
    ),
    search_projects=extend_schema(
        tags=["Sistema de Programas y Proyectos (SPP)"],
        description="Busca los proyectos registrados en el programa",
        summary="Busca los proyectos registrados en el programa",
        parameters=[
            OpenApiParameter(
                name="search", description="Criterio de búsqueda", type=str
            ),
            OpenApiParameter(
                name="limit", description="Cantidad de resultados", type=int
            ),
        ],
    ),
    search_entities=extend_schema(
        tags=["Sistema de Programas y Proyectos (SPP)"],
        description="Busca las entidades asociadas a proyectos del programa.",
        summary="Busca las entidades asociadas a proyectos del programa.",
        parameters=[
            OpenApiParameter(
                name="search", description="Criterio de búsqueda", type=str
            ),
            OpenApiParameter(
                name="limit", description="Cantidad de resultados", type=int
            ),
        ],
    ),
)
class ProgramProjectsViewSet(
    mixins.ProgramProjectsSearchMixin,
    mixins.ProgramProjectsEntitiesSearchMixin,
    viewsets.GenericViewSet,
):
    ...
```

Se extiende el schema para cada una de las acciones (_actions_) presentes en la vista.
Obligatorio especificar las etiquetas (tags) y la descripción.

Al extender la generación del esquema de las vistas podemos personalizar las
etiquetas ([tags](https://swagger.io/docs/specification/grouping-operations-with-tags/)) a las que se asocian cada
una de las vistas y agruparlas consecuentemente.

#### DO extender el schema de los campos en los serializers

Para los campos de tipo `SerializerMethodField` se hace necesario anotar y especificar el tipo de dato de dicho campo
para que se entender por el schema

```python
class ErrorDetailSerializer(serializers.Serializer):
    field_custom = serializers.SerializerMethodField()

    @extend_schema_field(OpenApiTypes.DATETIME)
    def get_field_custom(self, object):
        return '2020-03-06 20:54:00.104248'
```

> [!WARNING]
> No deben aparecer ningún mensaje de warning en consola asociado a errores en la documentación de la API. Estos
> mensajes de error describen de forma detalla el origen del error y como solucionarlo.
