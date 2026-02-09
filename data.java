import java.util.logging.Logger;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;

public class ExemploSonarQube {

    private static final Logger logger = Logger.getLogger(ExemploSonarQube.class.getName());

    public static void main(String[] args) {
        // Criando um objeto da classe LocalDate
        LocalDate data = LocalDate.of(2023, 1, 1);

        // Exibindo a data
        logger.info(String.format("A data é: %s", data.toString()));
    }
}