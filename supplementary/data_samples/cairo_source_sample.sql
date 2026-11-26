-- Load schema_sample.sql in an empty schema first.
-- Original selected INSERT tuples; only statement grouping and order are changed.
SET NAMES utf8mb4;
START TRANSACTION;

INSERT INTO `pivot` (`NUM_PIVOT`, `NUM_TYPE`, `NUM_EXISTENCE`) VALUES
(46763, 23, 1);

INSERT INTO `type` (`NUM_TYPE`, `FRA_TYPE`, `NUM_TYPE-SUPERTYPE`, `ENG_TYPE`, `NOTE`) VALUES
(23, 'Ville', 3, 'city', 'Paris, Tours, Belgrade...');

INSERT INTO `prolexeme_arb` (`NUM_PROLEXEME`, `LABEL_PROLEXEME`, `NUM_PIVOT`, `WIKIPEDIA_LINK`) VALUES
(20610, 'القاهرة', 46763, 'القاهرة');

INSERT INTO `prolexeme_eng` (`NUM_PROLEXEME`, `LABEL_PROLEXEME`, `NUM_PIVOT`, `WIKIPEDIA_LINK`) VALUES
(7702, 'Cairo', 46763, 'Cairo');

INSERT INTO `prolexeme_fra` (`NUM_PROLEXEME`, `LABEL_PROLEXEME`, `NUM_PIVOT`, `WIKIPEDIA_LINK`) VALUES
(46763, 'Le Caire', 46763, 'Le Caire');

INSERT INTO `derivative_arb` (`NUM_DERIVATIVE`, `LABEL_DERIVATIVE`, `NUM_PIVOT`, `NUM_DERIVATIVE_CATEGORY`, `NUM_ALIAS-ETYMOLOGY`, `NUM_DERIVATIVE-ETYMOLOGY`) VALUES
(1480, 'قاهري', 46763, 23, NULL, NULL),
(1481, 'قاهرية', 46763, 24, NULL, NULL),
(1482, 'قاهريون', 46763, 25, NULL, NULL),
(1483, 'قاهريين', 46763, 25, NULL, NULL),
(1484, 'قاهريات', 46763, 26, NULL, NULL);

INSERT INTO `derivative_category` (`NUM_DERIVATIVE_CATEGORY`, `FRA_CATEGORY`, `NOTE`, `NUM_PART_OF_SPEECH`, `ENG_CATEGORY`) VALUES
(23, 'Adjectif masculin relationnel', 'Pour l’arabe', NULL, NULL),
(24, 'Adjective feminin relationel', 'Pour l’arabe', NULL, NULL),
(25, 'Pluriel masculin', 'Pour l’arabe', NULL, NULL),
(26, 'Pluriel feminin', 'Pour l’arabe', NULL, NULL);

INSERT INTO `frequency_arb` (`NUM_PROLEXEME`, `NUM_YEAR_FREQUENCY`, `NUM_FREQUENCY`) VALUES
(20610, 19, 1),
(20610, 20, 1),
(20610, 21, 1),
(20610, 22, 1),
(20610, 23, 1);

INSERT INTO `frequency` (`NUM_FREQUENCY`, `FRA_FREQUENCY`, `ENG_FREQUENCY`) VALUES
(1, 'Fréquent', 'commonlyUsed');

INSERT INTO `year_frequency` (`NUM_YEAR_FREQUENCY`, `YEARNB`) VALUES
(19, 2019),
(20, 2020),
(21, 2021),
(22, 2022),
(23, 2023);

COMMIT;
