```java
import java.util.logging.Logger;

public class ExemploSonarQube {

    private static final Logger logger = Logger.getLogger(ExemploSonarQube.class.getName());

    public static void main(String[] args) {
        // Criando um objeto da classe Date
        java.util.Date data = new java.util.Date(2023 - 1900, 0, 1); // Uso de um construtor atualizado

        // Exibindo a data
        logger.info("A data Ã©: " + data);
    }
}
```