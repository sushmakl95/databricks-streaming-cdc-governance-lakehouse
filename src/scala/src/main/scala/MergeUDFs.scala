package io.lakehouse

import org.apache.spark.sql.SparkSession
import org.apache.spark.sql.functions.udf

/** Scala-side helpers for Delta MERGE predicates that benefit from JVM speed
  * (regex-heavy validation, hash computations, precise decimal math).
  */
object MergeUDFs {

  /** Returns true iff the Debezium op indicates a delete tombstone. */
  val isDelete = udf { (op: String) =>
    op != null && op.toLowerCase == "d"
  }

  /** Semantic version compare — used when merging events with a `schema_version`. */
  val semverNewer = udf { (a: String, b: String) =>
    def parts(v: String): Array[Int] =
      if (v == null) Array(0, 0, 0)
      else v.split('.').map(s => scala.util.Try(s.toInt).getOrElse(0))
    val (pa, pb) = (parts(a), parts(b))
    val len = pa.length.max(pb.length)
    (0 until len).exists(i => pa.applyOrElse(i, (_: Int) => 0) > pb.applyOrElse(i, (_: Int) => 0))
  }

  def register(spark: SparkSession): Unit = {
    spark.udf.register("is_delete", isDelete)
    spark.udf.register("semver_newer", semverNewer)
  }

  def main(args: Array[String]): Unit = {
    val spark = SparkSession.builder().appName("MergeUDFsRegistrar").getOrCreate()
    register(spark)
    println("Registered UDFs: is_delete, semver_newer")
    spark.stop()
  }
}
